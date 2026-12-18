'use strict';
exports.init=function(){
  if(process.type!=='renderer')return;
  const fs=require('fs'),path=require('path'),config=require('./config.json');
  const report={version:app.version,platform:process.platform,checks:[],exports:[],limitations:['Clipboard, printing, third-party plugins, code generation/reverse engineering and all dialogs require separate tests.']};
  const record=(name,passed,detail)=>report.checks.push(Object.assign({case:name,passed:passed},detail||{}));
  report.runtime={extension:__dirname,appPath:app.getAppPath(),home:process.env.HOME,appdata:process.env.APPDATA};
  const save=()=>fs.writeFileSync(path.join(config.output,'workflow.json'),JSON.stringify(report,null,2));
  function localizationAudit(){
    const words=require('./words.json').ui,missing=[],observed=[];
    function label(value,context){if(typeof value!=='string')return;observed.push(value);if(words[value]&&words[value]!==value)missing.push({text:value,context:context,expected:words[value]});}
    function menus(entries){(entries||[]).forEach(m=>{label(m.label,'menu:'+m.id);if(m.id!=='file.open-recent')menus(m.submenu);});}
    menus(app.menu.template);
    Object.values(app.contextMenu.templatesBySelector||{}).forEach(menus);
    Object.values(app.toolbox.items||{}).forEach(x=>label(x.label||x.title,'tool:'+x.id));
    Object.values(app.preferences.schemaMap||{}).forEach(p=>{label(p.name,'preference');Object.values(p.schema||{}).forEach(x=>{label(x.text,'preference');label(x.description,'preference');});});
    report.localization={observed:observed.length,untranslatedKnown:missing};
    record('localization:known-menu-toolbox-preference-text',missing.length===0,{examined:observed.length,missing:missing.length});
    const labels=app.menu.template.map(m=>m.label);
    record('localization:chinese-helper-and-main-menu',labels.includes('文件')&&labels.includes('中文助手'),{labels:labels});
  }
  app.once('app-ready',()=>setTimeout(async()=>{
    try{
      localizationAudit();
      const baseline=require('./baseline');
      baseline(app,record);
      const expanded=require('./expanded');
      report.created=expanded.run(app,record);
      const exporter=require(path.join(app.getAppPath(),'src/engine/diagram-export'));
      record('export:pdf-compatibility-exact-version',Boolean(exporter.exportToPDF.starumlChineseHeaderFix)===(app.version==='4.1.6'));
      const main=app.repository.select('@UMLClassDiagram')[0];
      if(app.engine.moveViews && app.diagrams.getEditor){
        try {const v=main.ownedViews.find(x=>x.model&&x.model.name==='订单已修改');const old=v.left;app.engine.moveViews(app.diagrams.getEditor(),[v],20,10);record('edit:move-with-engine',v.left===old+20);}
        catch(e){record('edit:move-with-engine',false,{error:String(e)});}
      }
      try {
        const cls=app.repository.select('@UMLClass').find(m=>m.name==='订单已修改');
        const fragment=path.join(config.output,'fragment.mfj');
        app.project.exportToFile(cls,fragment);
        const imported=app.project.importFromFile(app.project.getProject(),fragment);
        record('project:fragment-export-import',imported&&imported!==cls&&imported.name===cls.name&&imported.attributes[0].name===cls.attributes[0].name);
      } catch(e){record('project:fragment-export-import',false,{error:String(e)});}
      const expected=expanded.snapshot(app);
      const file=path.join(config.output,'expanded-model.mdj');
      await app.commands.execute('project:save',file);
      app.project.closeProject();
      await app.commands.execute('project:open',file);
      const restored=expanded.snapshot(app);
      record('project:save-close-reopen-all-model-fields',JSON.stringify(restored)===JSON.stringify(expected),{models:restored.length});
      const diagrams=app.repository.select('@Diagram');
      for(const d of diagrams){
        const base=path.join(config.output,d.getClassName());
        try{app.diagrams.setCurrentDiagram(d);exporter.exportToSVG(d,base+'.svg');exporter.exportToPNG(d,base+'.png');report.exports.push({type:d.getClassName(),name:d.name,svg:base+'.svg',png:base+'.png'});}
        catch(error){record('export:'+d.getClassName(),false,{error:String(error.stack||error)});}
      }
      const pdfPrototype=require(path.join(app.getAppPath(),'node_modules/pdfkit')).prototype;
      const originalPdfText=pdfPrototype.text;
      try{exporter.exportToPDF(diagrams,path.join(config.output,'all-diagrams.pdf'),{size:'A4',layout:'landscape',showName:true});record('export:pdf-request',true,{diagrams:diagrams.length});}
      catch(error){record('export:pdf-request',false,{error:String(error)});}
      record('export:pdf-text-method-restored',pdfPrototype.text===originalPdfText);
      const cls=app.repository.select('@UMLClass').find(m=>m.name==='订单已修改');
      app.selections.selectModel(cls);
      await new Promise(resolve=>setTimeout(resolve,300));
      const propertyText=Array.from(document.querySelectorAll('[data-id="propertyEditor"] .property-grid tr')).map(row=>row.cells&&row.cells[0]?row.cells[0].textContent.trim():'').filter(Boolean);
      report.localization.propertyLabels=propertyText;
      record('localization:class-property-labels',propertyText.some(s=>s.includes('名称'))&&!propertyText.includes('name'),{labels:propertyText});
      save();
      setTimeout(()=>{fs.writeFileSync(path.join(config.output,'complete.txt'),'done');},4000);
    }catch(error){report.error=String(error.stack||error);save();fs.writeFileSync(path.join(config.output,'complete.txt'),'error');}
  },2000));
};
