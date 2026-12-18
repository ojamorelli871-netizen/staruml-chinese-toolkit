'use strict';

// Runs against the application's real repository, factory, command and undo APIs.
// No models are loaded from prebuilt MDJ fixtures for the creation checks.
function combinedModelWorkflow(app, record) {
  const assert = (condition, message) => { if (!condition) throw new Error(message); };
  const fresh = app.project.newProject();
  assert(fresh && !app.repository.select('@UMLClass').length, 'New project is not empty');
  app.engine.setProperty(fresh, 'name', '汉化联合验证');
  record('new-project', true);
  const ids = typeof app.commands.getIds === 'function' ? app.commands.getIds() : Object.keys(app.commands.commands);
  const helperIds = ids.filter(id => id.startsWith('cnhelper:'));
  assert(helperIds.length === 102, 'Expected 102 Chinese helper commands, got ' + helperIds.length);
  record('chinese-helper-commands', true, {count: helperIds.length});

  function createDiagram(id, title) {
    const before = app.repository.select('@Diagram').map(d => d._id);
    app.selections.selectModel(fresh);
    app.commands.execute('cnhelper:run--' + id);
    const diagram = app.repository.select('@Diagram').find(d => !before.includes(d._id) && d.getClassName() === id);
    assert(diagram, 'Chinese helper did not create ' + id);
    app.engine.setProperty(diagram, 'name', title);
    app.diagrams.setCurrentDiagram(diagram);
    return diagram;
  }
  function node(id, diagram, name, x, y) {
    const view = app.factory.createModelAndView({id, diagram, parent:diagram._parent,
      x1:x, y1:y, x2:x+180, y2:y+100, modelInitializer:m => {m.name=name;}});
    assert(view && view.model && view.model.name === name, 'Creation failed: ' + id);
    return view;
  }
  function edge(id, diagram, tail, head) {
    const view = app.factory.createModelAndView({id, diagram, parent:diagram._parent,
      tailView:tail, headView:head, tailModel:tail.model, headModel:head.model,
      x1:tail.left+90, y1:tail.top+50, x2:head.left+90, y2:head.top+50});
    assert(view && view.model, 'Creation failed: ' + id);
    return view;
  }
  const diagram = createDiagram('UMLClassDiagram', '订单类图');
  record('chinese-menu-create-class-diagram', true);
  const customer = node('UMLClass', diagram, '客户', 80, 80);
  const order = node('UMLClass', diagram, '订单', 400, 80);
  const relationship = edge('UMLAssociation', diagram, customer, order);
  assert(relationship.model.end1.reference === customer.model && relationship.model.end2.reference === order.model, 'Association endpoints do not match');
  record('classes-and-association', true, {classes:2, association:1});
  const attribute = app.factory.createModel({id:'UMLAttribute',parent:order.model,field:'attributes',modelInitializer:m=>{m.name='订单编号';m.type='String';}});
  const operation = app.factory.createModel({id:'UMLOperation',parent:order.model,field:'operations',modelInitializer:m=>{m.name='提交订单';}});
  assert(attribute && operation && order.model.attributes.length===1 && order.model.operations.length===1, 'Attribute or operation missing');
  app.engine.setProperty(order.model, 'isAbstract', true);
  record('attributes-operations-properties', true);
  app.engine.setProperty(order.model, 'name', '订单已修改');
  assert(order.model.name==='订单已修改', 'Rename failed');
  app.repository.undo();
  assert(order.model.name==='订单', 'Undo failed');
  app.repository.redo();
  assert(order.model.name==='订单已修改', 'Redo failed');
  record('rename-undo-redo', true);
  app.engine.setProperty(customer, 'left', 110);
  app.engine.setProperty(customer, 'fillColor', '#e8f5e9');
  assert(customer.left===110 && customer.fillColor==='#e8f5e9', 'View properties not applied');
  record('position-and-style', true);
  const disposable = node('UMLClass', diagram, '临时类', 80, 300);
  const disposableId = disposable.model._id;
  app.engine.deleteElements([disposable.model], [disposable]);
  assert(!app.repository.get(disposableId), 'Delete did not remove model');
  app.repository.undo();
  assert(app.repository.get(disposableId), 'Undo delete failed');
  app.repository.redo();
  assert(!app.repository.get(disposableId), 'Redo delete failed');
  record('delete-undo-redo', true);

  const useCase = createDiagram('UMLUseCaseDiagram', '下单用例图');
  const actor = node('UMLActor', useCase, '用户', 80, 100);
  const action = node('UMLUseCase', useCase, '提交订单', 380, 100);
  edge('UMLAssociation', useCase, actor, action);
  record('use-case-diagram-and-elements', true);
  const activity = createDiagram('UMLActivityDiagram', '订单活动图');
  const first = node('UMLAction', activity, '校验订单', 80, 100);
  const second = node('UMLAction', activity, '保存订单', 380, 100);
  edge('UMLControlFlow', activity, first, second);
  record('activity-diagram-and-flow', true);
  if (parseInt(app.version,10)>=6) {
    const blocks = createDiagram('SysMLBlockDefinitionDiagram', '系统模块图');
    node('SysMLBlock', blocks, '订单系统', 100, 100);
    record('professional-sysml-create', true);
  }
  app.diagrams.setCurrentDiagram(diagram);
  app.selections.selectModel(order.model);
  return {diagramId:diagram._id, projectId:fresh._id, orderId:order.model._id,
    classes:app.repository.select('@UMLClass').length, diagrams:app.repository.select('@Diagram').length};
}
if (typeof module !== 'undefined') module.exports = combinedModelWorkflow;
