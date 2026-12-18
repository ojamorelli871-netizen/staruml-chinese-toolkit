'use strict';

function expandedSnapshot(app) {
  return app.repository.select('@Model').map(function (m) {
    const row = {id:m._id, type:m.getClassName(), name:m.name, parent:m._parent && m._parent._id};
    ['documentation','stereotype','visibility','isAbstract','isStatic','multiplicity','guard','text','id','type'].forEach(function (key) {
      const value=m[key];
      if (typeof value==='string'||typeof value==='boolean'||typeof value==='number')row['field:'+key]=value;
    });
    ['source','target','reference','represent'].forEach(function(key){if(m[key]&&m[key]._id)row[key]=m[key]._id;});
    ['end1','end2'].forEach(function(key){if(m[key])row[key]={reference:m[key].reference&&m[key].reference._id,aggregation:m[key].aggregation,navigable:m[key].navigable,multiplicity:m[key].multiplicity};});
    ['attributes','operations','parameters','literals','tags'].forEach(function(key){if(Array.isArray(m[key]))row[key]=m[key].map(function(v){return v._id;});});
    return row;
  }).sort(function(a,b){return a.id.localeCompare(b.id);});
}

function expandedModelWorkflow(app, record) {
  const types=app.type || type;
  const root=app.project.getProject();
  const diagrams=[];
  const assert=function(value,message){if(!value)throw Error(message);};
  function attempt(name, fn) {
    try {const detail=fn();record(name,true,detail||{});}
    catch(error){record(name,false,{error:String(error.stack||error)});}
  }
  function diagram(id,title,parent) {
    const d=app.factory.createDiagram({id:id,parent:parent||root,diagramInitializer:function(m){m.name=title;}});
    assert(d && d.getClassName()===id,'Diagram factory failed: '+id);
    app.engine.setProperty(d,'name',title);
    app.diagrams.setCurrentDiagram(d);
    diagrams.push(d);
    return d;
  }
  function node(id,d,title,x,y,extra) {
    const options={id:id,diagram:d,parent:d._parent,x1:x,y1:y,x2:x+160,y2:y+100,
      modelInitializer:function(m){m.name=title;}};
    Object.assign(options,extra||{});
    const v=app.factory.createModelAndView(options);
    assert(v && v.model,'Node factory failed: '+id);
    assert(v.model.name===title,'Chinese name was not retained: '+id);
    return v;
  }
  function edge(id,d,a,b) {
    const v=app.factory.createModelAndView({id:id,diagram:d,parent:d._parent,tailView:a,headView:b,
      tailModel:a.model,headModel:b.model,x1:a.left+80,y1:a.top+70,x2:b.left+80,y2:b.top+70,
      modelInitializer:function(m){m.name='验证关系';}});
    assert(v && v.model,'Edge factory failed: '+id);
    const m=v.model;
    if(m.source&&m.target)assert(m.source===a.model&&m.target===b.model,'Directed endpoints changed');
    if(m.end1&&m.end2)assert(m.end1.reference===a.model&&m.end2.reference===b.model,'Association endpoints changed');
    return v;
  }
  const cases=[
    ['UMLPackageDiagram','包图','UMLPackage','UMLDependency'],
    ['UMLObjectDiagram','对象图','UMLObject','UMLLink'],
    ['UMLComponentDiagram','组件图','UMLComponent','UMLDependency'],
    ['UMLDeploymentDiagram','部署图','UMLNode','UMLDependency'],
    ['UMLCompositeStructureDiagram','组合结构图','UMLClass','UMLDependency'],
    ['UMLSequenceDiagram','时序图','UMLLifeline','UMLMessage'],
    ['UMLCommunicationDiagram','通信图','UMLLifeline','UMLMessage'],
    ['UMLStatechartDiagram','状态机图','UMLState','UMLTransition'],
    ['UMLInformationFlowDiagram','信息流图','UMLInformationItem','UMLInformationFlow'],
    ['UMLInteractionOverviewDiagram','交互概览图','UMLAction','UMLControlFlow'],
    ['ERDDiagram','实体关系图','ERDEntity','ERDRelationship'],
    ['FCFlowchartDiagram','流程图','FCProcess','FCFlow'],
    ['DFDDiagram','数据流图','DFDProcess','DFDDataFlow'],
    ['MMMindmapDiagram','思维导图','MMNode','MMEdge'],
    ['C4Diagram','软件架构图','C4SoftwareSystem','C4Relationship'],
    ['BPMNDiagram','业务流程图','BPMNTask','BPMNSequenceFlow']
  ];
  cases.forEach(function(c){
    if(!types[c[0]]){record('diagram:'+c[0],null,{status:'unsupported',reason:'Diagram type absent in this version'});return;}
    attempt('diagram:'+c[0],function(){const d=diagram(c[0],c[1]);const a=node(c[2],d,c[1]+'甲',100,100);const b=node(c[2],d,c[1]+'乙',420,100);const e=edge(c[3],d,a,b);return {diagram:d._id,nodeType:c[2],relationshipType:e.model.getClassName()};});
  });
  attempt('diagram:UMLProfileDiagram',function(){const d=diagram('UMLProfileDiagram','剖面图');const a=node('UMLStereotype',d,'业务实体',100,100);const b=node('UMLMetaClass',d,'UMLClass',420,100);edge('UMLExtension',d,a,b);return {diagram:d._id};});
  attempt('diagram:UMLTimingDiagram',function(){const d=diagram('UMLTimingDiagram','定时图');const frame=d.ownedViews.find(function(v){return v.getClassName()==='UMLTimingFrameView';});assert(frame,'Timing frame absent');const line=node('UMLLifeline',d,'设备状态',100,140,{tailView:frame});node('UMLTimingState',d,'运行中',140,170,{tailView:line,tailModel:line.model});return {diagram:d._id};});
  if(parseInt(app.version,10)>=6) {
    [['SysMLRequirementDiagram','需求图','SysMLRequirement','SysMLDeriveReqt'],
     ['SysMLInternalBlockDiagram','内部模块图','SysMLPart','SysMLConnector'],
     ['SysMLParametricDiagram','参数图','SysMLPart','SysMLConnector']].forEach(function(c){
       attempt('diagram:'+c[0],function(){const parent=c[0]==='SysMLRequirementDiagram'?root:app.factory.createModel({id:'SysMLBlock',parent:root,field:'ownedElements',modelInitializer:function(m){m.name=c[1]+'所属模块';}});const d=diagram(c[0],c[1],parent);const a=node(c[2],d,c[1]+'甲',100,100);const b=node(c[2],d,c[1]+'乙',420,100);edge(c[3],d,a,b);return {diagram:d._id};});
     });
  }
  const main=app.repository.select('@UMLClassDiagram')[0];
  app.diagrams.setCurrentDiagram(main);
  const order=app.repository.select('@UMLClass').find(function(m){return m.name==='订单已修改';});
  attempt('edit:documentation-stereotype-visibility',function(){
    assert(order,'Main class missing');
    app.engine.setProperty(order,'documentation','中文说明：包含标点、English 与数字 123。');
    app.engine.setProperty(order,'stereotype','业务实体');
    app.engine.setProperty(order.attributes[0],'visibility','private');
    app.engine.setProperty(order.attributes[0],'isStatic',true);
    assert(order.documentation.indexOf('中文说明')===0&&order.stereotype==='业务实体'&&order.attributes[0].visibility==='private'&&order.attributes[0].isStatic,'Property editing failed');
  });
  attempt('edit:operation-parameter',function(){
    const parameter=app.factory.createModel({id:'UMLParameter',parent:order.operations[0],field:'parameters',modelInitializer:function(m){m.name='订单参数';m.type='String';}});
    assert(parameter&&order.operations[0].parameters.indexOf(parameter)>=0,'Parameter was not attached');
  });
  attempt('edit:enumeration-literals',function(){
    const v=node('UMLEnumeration',main,'订单状态',90,350);
    const literal=app.factory.createModel({id:'UMLEnumerationLiteral',parent:v.model,field:'literals',modelInitializer:function(m){m.name='已提交';}});
    assert(literal&&v.model.literals[0]===literal,'Enumeration literal missing');
  });
  attempt('edit:generalization-interface-realization',function(){
    const parent=node('UMLClass',main,'基础订单',700,80);
    const iface=node('UMLInterface',main,'提交接口',700,350);
    const v=main.ownedViews.find(function(x){return x.model===order;});
    edge('UMLGeneralization',main,v,parent);edge('UMLInterfaceRealization',main,v,iface);
  });
  attempt('edit:association-multiplicity',function(){
    const association=app.repository.select('@UMLAssociation')[0];
    app.engine.setProperty(association.end1,'multiplicity','1');
    app.engine.setProperty(association.end2,'multiplicity','0..*');
    app.engine.setProperty(association.end2,'aggregation','composite');
    assert(association.end1.multiplicity==='1'&&association.end2.multiplicity==='0..*'&&association.end2.aggregation==='composite','Association values differ');
  });
  attempt('edit:delete-connected-element-and-undo',function(){
    const a=node('UMLClass',main,'可删除元素甲',800,500),b=node('UMLClass',main,'可删除元素乙',1100,500);
    const relation=edge('UMLAssociation',main,a,b), id=a.model._id,rid=relation.model._id;
    app.engine.deleteElements([a.model],[a]);
    assert(!app.repository.get(id)&&!app.repository.get(rid),'Dependent association remained');
    app.repository.undo();
    assert(app.repository.get(id)&&app.repository.get(rid),'Undo did not restore connected elements');
    app.repository.redo();
    assert(!app.repository.get(id)&&!app.repository.get(rid),'Redo did not remove connected elements');
  });
  const all=app.repository.select('@Diagram');
  all.forEach(function(d){
    d.ownedViews.forEach(function(v){if(typeof v.fillColor==='string')app.engine.setProperty(v,'fillColor','#ffffff');if(typeof v.fontColor==='string')app.engine.setProperty(v,'fontColor','#000000');if(typeof v.lineColor==='string')app.engine.setProperty(v,'lineColor','#000000');});
  });
  app.diagrams.setCurrentDiagram(main);
  app.selections.selectModel(order);
  return {diagrams:all.map(function(d){return {id:d._id,type:d.getClassName(),name:d.name,views:d.ownedViews.length};}),snapshot:expandedSnapshot(app)};
}

if(typeof module!=='undefined')module.exports={run:expandedModelWorkflow,snapshot:expandedSnapshot};
