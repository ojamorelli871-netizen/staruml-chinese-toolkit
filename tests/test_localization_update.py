import ast
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    'localization_update', Path(__file__).resolve().parents[1] / 'tools/localization_update.py')
up = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(up)


class UpdateTests(unittest.TestCase):
    def setUp(self):
        temporary_root = up.ROOT / 'workspace/tests/localization-update'
        temporary_root.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=str(temporary_root))
        self.root = Path(self.temp.name)
        self.source = self.root / 'app'
        self.output = self.root / 'output'
        self.source.mkdir()
        (self.source / 'staruml').write_bytes(b'fixture binary; never executed')
        self.menu = Path('resources/default/menus/win32.json')
        self.toolbox = Path('extensions/essential/uml/toolbox/uml.json')
        self.put(self.menu, {'menu': [{'id': 'file', 'label': 'File', 'submenu': [
            {'label': 'Export', 'command': 'project:export-staruml-v7',
             'command-arg': {'label': 'File', 'name': 'User model'}}]}]})
        self.put(self.toolbox,
                 [{'label': 'Class', 'items': [{'label': 'Class', 'type': 'UMLClass'}]}])
        self.dictionary = self.root / 'dictionary.json'
        self.words({'File': '文件', 'Export': '导出', 'Class': '类'})

    def tearDown(self):
        self.temp.cleanup()

    def put(self, rel, data):
        up.write_json(self.source / rel, data)

    def words(self, ui):
        up.write_json(self.dictionary, {'schema': 1, 'ui': ui})

    def scan(self):
        return up.scan(self.source, [self.dictionary])

    def build(self):
        return up.run_once(self.source, self.output, [self.dictionary], True)

    def test_build_preserves_commands_models_binary_and_source(self):
        model = self.source / 'example.mdj'
        model.write_text('{"name":"File"}', encoding='utf-8')
        source_before = {name: up.digest(self.source / name)
                         for name, *_ in up.tree_state(self.source)}
        result = self.build()
        dest = Path(result['directory'])
        menu = up.read_json(dest / self.menu)
        self.assertEqual(menu['menu'][0]['label'], '文件')
        child = menu['menu'][0]['submenu'][0]
        self.assertEqual(child['command-arg'], {'label': 'File', 'name': 'User model'})
        self.assertEqual(child['command'], 'project:export-staruml-v7')
        self.assertEqual(up.digest(dest / 'staruml'), up.digest(self.source / 'staruml'))
        self.assertEqual(up.digest(dest / 'example.mdj'), up.digest(model))
        source_after = {name: up.digest(self.source / name)
                        for name, *_ in up.tree_state(self.source)}
        self.assertEqual(source_before, source_after)
        self.assertEqual(self.build()['status'], 'unchanged')

    def test_new_plugin_file_is_discovered_and_unknown_queued(self):
        rel = Path('extensions/default/new-plugin/menus/new-dialog.json')
        self.put(rel, {'menu': [{'label': 'File'}, {'label': 'Brand New Feature'}]})
        report, changes, _ = self.scan()
        self.assertIn(rel.as_posix(), changes)
        self.assertEqual(changes[rel.as_posix()]['menu'][1]['label'], 'Brand New Feature')
        self.assertEqual(report['unmatched'][0]['source'], 'Brand New Feature')

    def test_nested_resource_discovery(self):
        self.put(Path('extensions/default/new-plugin/menus/nested/menu.json'),
                 {'menu': [{'label': 'File'}]})
        self.assertEqual(self.scan()[0]['changedFiles'], 3)

    def test_catalog_update_builds_new_copy_and_keeps_old(self):
        first = Path(self.build()['directory'])
        self.words({'File': '文件菜单', 'Class': '类', 'Export': '导出'})
        second = Path(self.build()['directory'])
        self.assertNotEqual(first, second)
        self.assertEqual(up.read_json(first / self.menu)['menu'][0]['label'], '文件')
        self.assertEqual(up.read_json(second / self.menu)['menu'][0]['label'], '文件菜单')

    def test_resource_update_and_diff(self):
        self.build()
        self.put(self.menu,
                 {'menu': [{'label': 'New Feature', 'command': 'project:export-staruml-v7'}]})
        result = self.build()
        report = up.read_json(self.output / 'scan.json')
        self.assertEqual(report['delta']['changed'][0]['after'], 'New Feature')
        self.assertEqual(result['unmatchedTerms'], 1)

    def test_executable_update_rebuilds_without_editing_it(self):
        first = self.build()['directory']
        (self.source / 'staruml').write_bytes(b'updated fixture binary')
        second = self.build()['directory']
        self.assertNotEqual(first, second)
        self.assertEqual((Path(second) / 'staruml').read_bytes(), b'updated fixture binary')

    def test_malformed_resource_preserves_previous_pointer(self):
        self.build()
        before = (self.output / 'current.json').read_bytes()
        self.put(self.menu, {'menu': 'project:export-staruml-v7'})
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual((self.output / 'current.json').read_bytes(), before)

    def test_missing_layout_marker_is_rejected(self):
        self.put(self.menu, {'menu': [{'label': 'File'}]})
        with self.assertRaisesRegex(ValueError, 'layout'):
            self.scan()

    def test_source_change_after_scan_is_rejected(self):
        report, changes, before = self.scan()
        (self.source / 'staruml').write_bytes(b'update in progress')
        with self.assertRaisesRegex(ValueError, 'Source changed'):
            up.rebuild(self.source, self.output, report, changes, before)
        self.assertFalse((self.output / 'current.json').exists())

    def test_source_change_during_copy_preserves_previous(self):
        self.build()
        before_pointer = (self.output / 'current.json').read_bytes()
        self.words({'File': '文件菜单'})
        report, changes, before = self.scan()
        original = up.shutil.copy2

        def racing(src, dst):
            result = original(src, dst)
            if Path(src).name == 'staruml':
                (self.source / 'new-file').write_text('updating', encoding='utf-8')
            return result

        with patch.object(up.shutil, 'copy2', side_effect=racing):
            with self.assertRaisesRegex(ValueError, 'Source changed'):
                up.rebuild(self.source, self.output, report, changes, before)
        self.assertEqual((self.output / 'current.json').read_bytes(), before_pointer)

    def test_modified_copy_is_not_reused(self):
        dest = Path(self.build()['directory'])
        (dest / 'staruml').write_bytes(b'modified')
        with self.assertRaisesRegex(ValueError, 'modified'):
            self.build()

    def test_output_inside_source_rejected(self):
        with self.assertRaises(ValueError):
            up.run_once(self.source, self.source / 'output', [self.dictionary], True)

    def test_output_outside_project_rejected_before_write(self):
        outside = up.ROOT.parent / 'must-not-be-created'
        with self.assertRaisesRegex(ValueError, 'project workspace'):
            up.project_output(outside)
        self.assertFalse(outside.exists())

    def test_project_on_c_drive_rejected(self):
        candidate = Path('C:/toolkit') if up.os.name == 'nt' else Path('/mnt/c/toolkit')
        with patch.object(up, 'ROOT', candidate):
            with self.assertRaisesRegex(ValueError, 'outside C'):
                up.project_root()

    def test_translated_copy_not_accepted_as_source(self):
        dest = Path(self.build()['directory'])
        with self.assertRaisesRegex(ValueError, 'original'):
            up.scan(dest, [self.dictionary])

    def test_catalog_invalid_and_duplicate_keys_rejected(self):
        self.dictionary.write_text('{"ui":{"File":"一","File":"二"}}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            self.scan()
        self.words({'Export {name}': '导出'})
        with self.assertRaisesRegex(ValueError, 'placeholders'):
            self.scan()

    def test_custom_catalog_overrides_reported(self):
        other = self.root / 'other.json'
        up.write_json(other, {'ui': {'File': '文件菜单'}})
        words, _, overrides = up.catalogs([self.dictionary, other])
        self.assertEqual(words['File'], '文件菜单')
        self.assertEqual(overrides, ['File'])

    def test_preference_values_and_font_names_unchanged(self):
        data = {'name': 'File', 'schema': {
            'mode': {'text': 'File', 'default': 'File',
                     'options': [{'text': 'File', 'value': 'File'}]},
            'font': {'text': 'File', 'type': 'font',
                     'options': [{'text': 'File', 'value': 'File'}]}}}
        rel = Path('resources/default/preferences/test.json')
        self.put(rel, data)
        changed = self.scan()[1][rel.as_posix()]
        self.assertEqual(changed['schema']['mode']['default'], 'File')
        self.assertEqual(changed['schema']['mode']['options'][0],
                         {'text': '文件', 'value': 'File'})
        self.assertEqual(changed['schema']['font']['options'][0]['text'], 'File')

    def test_quickedit_command_args_unchanged(self):
        data = {'components': [{'hint': 'File',
                                'items': [{'text': 'File', 'value': 'File'}],
                                'command-arg': {'hint': 'File'}}]}
        changed = copy.deepcopy(data)
        for parent, key, _ in up.display_fields(changed, 'quickedits'):
            parent[key] = '文件'
        self.assertEqual(changed['components'][0]['command-arg'], {'hint': 'File'})
        self.assertEqual(changed['components'][0]['items'][0]['value'], 'File')

    def test_watch_waits_for_stability_and_does_not_repeat(self):
        with patch.object(up, 'signature', side_effect=['a', 'b', 'b', 'b', 'b']), \
             patch.object(up.time, 'monotonic', side_effect=[0, 1, 2, 4, 5]), \
             patch.object(up.time, 'sleep',
                          side_effect=[None, None, None, None, KeyboardInterrupt]), \
             patch.object(up, 'run_once', return_value={'status': 'built'}) as run:
            with self.assertRaises(KeyboardInterrupt):
                up.watch(self.source, self.output, [self.dictionary], 1, 2, True,
                         lambda _: None)
            self.assertEqual(run.call_count, 1)

    def test_launch_passes_model_argument_without_shell(self):
        wanted = 'StarUML.exe' if up.sys.platform == 'win32' else 'staruml'
        (self.source / 'staruml').rename(self.source / wanted)
        with patch.object(up.subprocess, 'Popen') as popen:
            popen.return_value.pid = 123
            runtime = self.output / 'runtime'
            self.assertEqual(up.launch(self.source, ['model with spaces.mdj'], runtime), 123)
            self.assertEqual(popen.call_args[0][0],
                             [str(self.source / wanted), 'model with spaces.mdj'])
            self.assertFalse(popen.call_args[1]['shell'])
            self.assertEqual(popen.call_args[1]['env']['TEMP'], str(runtime / 'tmp'))
            self.assertEqual(popen.call_args[1]['env']['APPDATA'], str(runtime / 'config'))

    def test_old_modification_backup_cannot_be_relocated(self):
        (self.source / 'staruml.local-mode.json').write_text('{}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'backups'):
            self.scan()

    def test_unused_dictionary_terms_do_not_rebuild(self):
        first = self.build()
        self.words({'File': '文件', 'Export': '导出', 'Class': '类', 'Unused': '未使用'})
        second = self.build()
        self.assertEqual(second['status'], 'unchanged')
        self.assertEqual(first['directory'], second['directory'])

    def test_oversized_dictionary_rejected_before_loading(self):
        self.dictionary.write_bytes(b' ' * (up.MAX_CATALOG_BYTES + 1))
        with self.assertRaisesRegex(ValueError, '1 MiB'):
            self.scan()

    def test_no_network_client_or_package_updater(self):
        source = (up.ROOT / 'tools/localization_update.py').read_text(encoding='utf-8')
        tree = ast.parse(source)
        imports = {node.names[0].name.split('.')[0] for node in ast.walk(tree)
                   if isinstance(node, ast.Import)}
        imports.update(node.module.split('.')[0] for node in ast.walk(tree)
                       if isinstance(node, ast.ImportFrom) and node.module)
        self.assertTrue({'urllib', 'http', 'requests', 'socket'} .isdisjoint(imports))


if __name__ == '__main__':
    unittest.main()
