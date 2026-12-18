'use strict'

// This module also runs in QuickJS. Keep host calls inside the command handlers.
const { commands, terms, version } = {"commands":[{"section":"文件","label":"新建项目","target":"application:new","command":"cnhelper:run-application-new"},{"section":"文件","label":"打开项目…","target":"project:open","command":"cnhelper:run-project-open"},{"section":"文件","label":"保存","target":"project:save","command":"cnhelper:run-project-save"},{"section":"文件","label":"另存为…","target":"project:save-as","command":"cnhelper:run-project-save-as"},{"section":"文件","label":"导入模型片段…","target":"project:import-fragment","command":"cnhelper:run-project-import-fragment"},{"section":"文件","label":"导出模型片段…","target":"project:export-fragment","command":"cnhelper:run-project-export-fragment"},{"section":"文件","label":"导出为 StarUML 7（仅 8 版）…","target":"project:export-staruml-v7","command":"cnhelper:run-project-export-staruml-v7"},{"section":"文件","label":"导出图片…","target":"project:export-image","command":"cnhelper:run-project-export-image"},{"section":"文件","label":"打印为 PDF…","target":"project:print-to-pdf","command":"cnhelper:run-project-print-to-pdf"},{"section":"文件","label":"偏好设置…","target":"application:preferences","command":"cnhelper:run-application-preferences"},{"section":"编辑与查找","label":"撤销","target":"edit:undo","command":"cnhelper:run-edit-undo"},{"section":"编辑与查找","label":"重做","target":"edit:redo","command":"cnhelper:run-edit-redo"},{"section":"编辑与查找","label":"剪切","target":"edit:cut","command":"cnhelper:run-edit-cut"},{"section":"编辑与查找","label":"复制","target":"edit:copy","command":"cnhelper:run-edit-copy"},{"section":"编辑与查找","label":"粘贴","target":"edit:paste","command":"cnhelper:run-edit-paste"},{"section":"编辑与查找","label":"将图复制为图片","target":"edit:copy-diagram-as-image","command":"cnhelper:run-edit-copy-diagram-as-image"},{"section":"编辑与查找","label":"全选","target":"edit:select-all","command":"cnhelper:run-edit-select-all"},{"section":"编辑与查找","label":"查找…","target":"find:find","command":"cnhelper:run-find-find"},{"section":"编辑与查找","label":"快速查找…","target":"view:quick-find","command":"cnhelper:run-view-quick-find"},{"section":"编辑与查找","label":"在模型浏览器中选中","target":"edit:select-in-explorer","command":"cnhelper:run-edit-select-in-explorer"},{"section":"编辑与查找","label":"在图中选中","target":"edit:select-in-diagram","command":"cnhelper:run-edit-select-in-diagram"},{"section":"编辑与查找","label":"打开子图","target":"edit:open-sub-diagram","command":"cnhelper:run-edit-open-sub-diagram"},{"section":"添加 UML 图","label":"类图","target":"@UMLClassDiagram","command":"cnhelper:run--UMLClassDiagram"},{"section":"添加 UML 图","label":"用例图","target":"@UMLUseCaseDiagram","command":"cnhelper:run--UMLUseCaseDiagram"},{"section":"添加 UML 图","label":"顺序图","target":"@UMLSequenceDiagram","command":"cnhelper:run--UMLSequenceDiagram"},{"section":"添加 UML 图","label":"活动图","target":"@UMLActivityDiagram","command":"cnhelper:run--UMLActivityDiagram"},{"section":"添加 UML 图","label":"状态机图","target":"@UMLStatechartDiagram","command":"cnhelper:run--UMLStatechartDiagram"},{"section":"添加 UML 图","label":"包图","target":"@UMLPackageDiagram","command":"cnhelper:run--UMLPackageDiagram"},{"section":"添加 UML 图","label":"对象图","target":"@UMLObjectDiagram","command":"cnhelper:run--UMLObjectDiagram"},{"section":"添加 UML 图","label":"组合结构图","target":"@UMLCompositeStructureDiagram","command":"cnhelper:run--UMLCompositeStructureDiagram"},{"section":"添加 UML 图","label":"组件图","target":"@UMLComponentDiagram","command":"cnhelper:run--UMLComponentDiagram"},{"section":"添加 UML 图","label":"部署图","target":"@UMLDeploymentDiagram","command":"cnhelper:run--UMLDeploymentDiagram"},{"section":"添加 UML 图","label":"通信图","target":"@UMLCommunicationDiagram","command":"cnhelper:run--UMLCommunicationDiagram"},{"section":"添加 UML 图","label":"定时图","target":"@UMLTimingDiagram","command":"cnhelper:run--UMLTimingDiagram"},{"section":"添加 UML 图","label":"交互概览图","target":"@UMLInteractionOverviewDiagram","command":"cnhelper:run--UMLInteractionOverviewDiagram"},{"section":"添加 UML 图","label":"信息流图","target":"@UMLInformationFlowDiagram","command":"cnhelper:run--UMLInformationFlowDiagram"},{"section":"添加 UML 图","label":"剖面图","target":"@UMLProfileDiagram","command":"cnhelper:run--UMLProfileDiagram"},{"section":"添加其他图","label":"实体关系图","target":"@ERDDiagram","command":"cnhelper:run--ERDDiagram"},{"section":"添加其他图","label":"流程图","target":"@FCFlowchartDiagram","command":"cnhelper:run--FCFlowchartDiagram"},{"section":"添加其他图","label":"数据流图","target":"@DFDDiagram","command":"cnhelper:run--DFDDiagram"},{"section":"添加其他图","label":"思维导图","target":"@MMMindmapDiagram","command":"cnhelper:run--MMMindmapDiagram"},{"section":"添加其他图","label":"BPMN 图","target":"@BPMNDiagram","command":"cnhelper:run--BPMNDiagram"},{"section":"添加其他图","label":"C4 图","target":"@C4Diagram","command":"cnhelper:run--C4Diagram"},{"section":"添加其他图","label":"需求图","target":"@SysMLRequirementDiagram","command":"cnhelper:run--SysMLRequirementDiagram"},{"section":"添加其他图","label":"块定义图","target":"@SysMLBlockDefinitionDiagram","command":"cnhelper:run--SysMLBlockDefinitionDiagram"},{"section":"添加其他图","label":"内部块图","target":"@SysMLInternalBlockDiagram","command":"cnhelper:run--SysMLInternalBlockDiagram"},{"section":"添加其他图","label":"参数图","target":"@SysMLParametricDiagram","command":"cnhelper:run--SysMLParametricDiagram"},{"section":"格式","label":"字体…","target":"format:font","command":"cnhelper:run-format-font"},{"section":"格式","label":"填充颜色…","target":"format:fill-color","command":"cnhelper:run-format-fill-color"},{"section":"格式","label":"线条颜色…","target":"format:line-color","command":"cnhelper:run-format-line-color"},{"section":"格式","label":"直角折线","target":"format:linestyle-rectilinear","command":"cnhelper:run-format-linestyle-rectilinear"},{"section":"格式","label":"斜线","target":"format:linestyle-oblique","command":"cnhelper:run-format-linestyle-oblique"},{"section":"格式","label":"圆角折线","target":"format:linestyle-roundrect","command":"cnhelper:run-format-linestyle-roundrect"},{"section":"格式","label":"曲线","target":"format:linestyle-curve","command":"cnhelper:run-format-linestyle-curve"},{"section":"格式","label":"自动调整大小","target":"format:auto-resize","command":"cnhelper:run-format-auto-resize"},{"section":"格式","label":"显示阴影","target":"format:show-shadow","command":"cnhelper:run-format-show-shadow"},{"section":"格式","label":"自动换行","target":"format:word-wrap","command":"cnhelper:run-format-word-wrap"},{"section":"格式","label":"显示可见性","target":"format:show-visibility","command":"cnhelper:run-format-show-visibility"},{"section":"格式","label":"显示类型","target":"format:show-type","command":"cnhelper:run-format-show-type"},{"section":"格式","label":"显示多重性","target":"format:show-multiplicity","command":"cnhelper:run-format-show-multiplicity"},{"section":"格式","label":"显示操作签名","target":"format:show-operation-signature","command":"cnhelper:run-format-show-operation-signature"},{"section":"对齐与布局","label":"置于顶层","target":"alignment:bring-to-front","command":"cnhelper:run-alignment-bring-to-front"},{"section":"对齐与布局","label":"置于底层","target":"alignment:send-to-back","command":"cnhelper:run-alignment-send-to-back"},{"section":"对齐与布局","label":"左对齐","target":"alignment:align-left","command":"cnhelper:run-alignment-align-left"},{"section":"对齐与布局","label":"水平居中","target":"alignment:align-center","command":"cnhelper:run-alignment-align-center"},{"section":"对齐与布局","label":"右对齐","target":"alignment:align-right","command":"cnhelper:run-alignment-align-right"},{"section":"对齐与布局","label":"顶端对齐","target":"alignment:align-top","command":"cnhelper:run-alignment-align-top"},{"section":"对齐与布局","label":"垂直居中","target":"alignment:align-middle","command":"cnhelper:run-alignment-align-middle"},{"section":"对齐与布局","label":"底端对齐","target":"alignment:align-bottom","command":"cnhelper:run-alignment-align-bottom"},{"section":"对齐与布局","label":"水平等间距","target":"alignment:space-equally-horizontally","command":"cnhelper:run-alignment-space-equally-horizontally"},{"section":"对齐与布局","label":"垂直等间距","target":"alignment:space-equally-vertically","command":"cnhelper:run-alignment-space-equally-vertically"},{"section":"对齐与布局","label":"自动布局","target":"diagram-layout:auto","command":"cnhelper:run-diagram-layout-auto"},{"section":"对齐与布局","label":"从上到下","target":"diagram-layout:top-bottom","command":"cnhelper:run-diagram-layout-top-bottom"},{"section":"对齐与布局","label":"从左到右","target":"diagram-layout:left-right","command":"cnhelper:run-diagram-layout-left-right"},{"section":"视图","label":"放大","target":"view:zoom-in","command":"cnhelper:run-view-zoom-in"},{"section":"视图","label":"缩小","target":"view:zoom-out","command":"cnhelper:run-view-zoom-out"},{"section":"视图","label":"实际大小","target":"view:actual-size","command":"cnhelper:run-view-actual-size"},{"section":"视图","label":"适应窗口","target":"view:fit-to-window","command":"cnhelper:run-view-fit-to-window"},{"section":"视图","label":"显示网格","target":"view:show-grid","command":"cnhelper:run-view-show-grid"},{"section":"视图","label":"对齐网格","target":"view:snap-to-grid","command":"cnhelper:run-view-snap-to-grid"},{"section":"视图","label":"上一个图","target":"view:previous-diagram","command":"cnhelper:run-view-previous-diagram"},{"section":"视图","label":"下一个图","target":"view:next-diagram","command":"cnhelper:run-view-next-diagram"},{"section":"视图","label":"工具箱","target":"view:toolbox","command":"cnhelper:run-view-toolbox"},{"section":"视图","label":"侧边栏","target":"view:sidebar","command":"cnhelper:run-view-sidebar"},{"section":"视图","label":"导航器","target":"view:navigator","command":"cnhelper:run-view-navigator"},{"section":"视图","label":"编辑器","target":"view:editors","command":"cnhelper:run-view-editors"},{"section":"视图","label":"图表缩略图","target":"diagram-thumbnails:toggle","command":"cnhelper:run-diagram-thumbnails-toggle"},{"section":"视图","label":"小地图","target":"minimap:toggle","command":"cnhelper:run-minimap-toggle"},{"section":"视图","label":"关系视图","target":"relationship-view:toggle","command":"cnhelper:run-relationship-view-toggle"},{"section":"工具与帮助","label":"命令面板…","target":"view:command-palette","command":"cnhelper:run-view-command-palette"},{"section":"工具与帮助","label":"标签编辑器…","target":"model:tag-editor","command":"cnhelper:run-model-tag-editor"},{"section":"工具与帮助","label":"使用 Mermaid 生成图表…","target":"mermaid:show-mermaid-dialog","command":"cnhelper:run-mermaid-show-mermaid-dialog"},{"section":"工具与帮助","label":"生成概览图","target":"diagram-generator:overview","command":"cnhelper:run-diagram-generator-overview"},{"section":"工具与帮助","label":"生成包结构图","target":"diagram-generator:package-structure","command":"cnhelper:run-diagram-generator-package-structure"},{"section":"工具与帮助","label":"扩展管理器…","target":"tools:extension-manager","command":"cnhelper:run-tools-extension-manager"},{"section":"工具与帮助","label":"使用文档…","target":"help:documentation","command":"cnhelper:run-help-documentation"},{"section":"工具与帮助","label":"关于 StarUML","target":"help:about","command":"cnhelper:run-help-about"}],"terms":{"Class":["类","描述一组对象共有的属性和操作，例如“订单”。"],"Object":["对象","类的一个具体实例，例如编号为 1001 的订单。"],"Interface":["接口","约定对外提供的操作，由具体类型实现。"],"Abstract Class":["抽象类","用于提取共性，不能直接创建实例。"],"Attribute":["属性","记录实例上的值，例如订单金额。"],"Operation":["操作","类型对外声明的行为，可以带参数和返回值。"],"Method":["方法","实现某个操作的具体行为。"],"Association":["关联","两类实例之间可长期存在的联系。先考虑两端各能连接多少个实例。"],"Directed Association":["有向关联","箭头指向可从另一端访问的对象。"],"Aggregation":["聚合","弱整体与部分关系。空心菱形画在整体端，部分可独立存在。"],"Composition":["组合","强整体与部分关系。实心菱形画在整体端，同一部分同时至多归一个整体所有。"],"Generalization":["泛化","用空心三角形实线指向更一般的类型，例如从猫指向动物。"],"Inheritance":["继承","特化类型获得一般类型定义的特征。"],"Dependency":["依赖","一个元素使用另一个元素。虚线箭头从使用方指向被使用方。"],"Realization":["实现","一个元素履行另一个元素给出的约定。"],"Interface Realization":["接口实现","虚线空心三角形指向被实现的接口。"],"Multiplicity":["多重性","1 表示恰好一个，0..1 表示可选，0..* 表示任意个，1..* 表示至少一个。"],"Visibility":["可见性","常用符号有 + 公有、- 私有、# 受保护、~ 包内。"],"Actor":["参与者","在系统外部与系统交互的角色，可以是人或其他系统。"],"Use Case":["用例","从外部角色的角度描述系统提供的目标或服务。"],"Include":["包含","基础用例引用另一个用例的行为，箭头指向被包含用例。"],"Extend":["扩展","在指定条件下为基础用例添加行为，箭头指向基础用例。"],"Lifeline":["生命线","表示某个参与对象在一次交互中的存在。"],"Message":["消息","表示参与者之间的一次通信，顺序图通常从上往下阅读。"],"Combined Fragment":["组合片段","用 alt、opt、loop 等运算符表达分支、可选行为和循环。"],"State":["状态","对象在一段时间内满足的条件或所处的阶段。"],"Transition":["迁移","从源状态到目标状态的变化，可带触发器、守卫条件和效果。"],"Decision Node":["决策节点","根据出边的守卫条件选择一条路径。"],"Merge Node":["合并节点","把互斥路径汇入同一后续流程，不等待其他路径。"],"Fork Node":["分叉节点","把一条执行路径拆成多个可并行推进的分支。"],"Join Node":["汇合节点","同步多个并行分支，再继续执行。"],"Component":["组件","封装实现并通过明确接口与其他部分协作的单元。"],"Node":["节点","部署环境中的计算资源，可承载软件制品。"],"Artifact":["制品","可交付或部署的具体文件，例如程序包。"],"Package":["包","组织模型元素的命名空间。"],"Class Diagram":["类图","展示类型、属性、操作和静态关系。"],"Use Case Diagram":["用例图","展示系统边界、外部参与者与系统提供的服务。"],"Sequence Diagram":["顺序图","按时间顺序展示参与对象之间交换的消息，也称时序图。"],"Activity Diagram":["活动图","展示工作流、条件分支、并行步骤与数据传递。"],"State Machine Diagram":["状态机图","展示对象在事件作用下如何在状态之间变化。"],"Deployment Diagram":["部署图","表示运行环境和制品分布。"],"Component Diagram":["组件图","描述软件模块、接口与依赖。"],"Entity":["实体","数据库中一类需要记录的对象，例如客户。"],"Primary Key":["主键","在一张表内唯一标识一条记录。"],"Foreign Key":["外键","引用目标表中的键，用于保持记录间的关联。"],"Model":["模型"],"Project":["项目"],"Diagram":["图"],"Profile":["剖面"],"Stereotype":["构造型"],"Constraint":["约束"],"Tag":["标签"],"Comment":["注释"],"Note":["便签"],"Note Link":["便签连线"],"Text":["文本"],"Rectangle":["矩形"],"Rounded Rectangle":["圆角矩形"],"Ellipse":["椭圆"],"Line":["线段"],"Image":["图片"],"Freehand":["自由绘制"],"Annotation":["批注"],"Annotations":["批注工具"],"Common":["通用工具"],"Basic":["基础工具"],"Classes":["类与关系"],"Classes (Basic)":["类的基础工具"],"Classes (Advanced)":["类的高级工具"],"Use Cases":["用例工具"],"Interactions":["交互工具"],"Activities":["活动工具"],"State Machines":["状态机工具"],"Components":["组件工具"],"Deployments":["部署工具"],"Packages":["包工具"],"Object Diagram":["对象图"],"Package Diagram":["包图"],"Profile Diagram":["剖面图"],"Statechart Diagram":["状态机图"],"Composite Structure Diagram":["组合结构图"],"Communication Diagram":["通信图"],"Timing Diagram":["定时图"],"Interaction Overview Diagram":["交互概览图"],"Information Flow Diagram":["信息流图"],"Classifiers":["分类器"],"Classifier":["分类器"],"Data Type":["数据类型"],"Primitive Type":["基本类型"],"Enumeration":["枚举"],"Enumeration Literal":["枚举值"],"Signal":["信号"],"Exception":["异常"],"Association Class":["关联类"],"Association End":["关联端"],"N-ary Association":["多元关联"],"Directed Aggregation":["有向聚合"],"Directed Composition":["有向组合"],"Usage":["使用"],"Abstraction":["抽象"],"Substitution":["替代"],"Template Binding":["模板绑定"],"Template Parameter":["模板参数"],"Parameter":["参数"],"Return Type":["返回类型"],"Static":["静态"],"Abstract":["抽象"],"Derived":["派生"],"Public":["公有"],"Private":["私有"],"Protected":["受保护"],"Namespace":["命名空间"],"Name":["名称"],"Type":["类型"],"Value":["值"],"Default Value":["默认值"],"Direction":["方向"],"Parameter Direction":["参数方向"],"Navigability":["可导航性"],"Ordered":["有序"],"Unique":["唯一"],"Read Only":["只读"],"Link":["链接"],"Instance Specification":["实例规约"],"Slot":["槽"],"Port":["端口"],"Part":["部件"],"Connector":["连接器"],"Collaboration":["协作"],"Collaboration Use":["协作用法"],"Subsystem":["子系统"],"Boundary":["边界"],"Subject":["主体"],"System Boundary":["系统边界"],"Extension Point":["扩展点"],"Interaction":["交互"],"Interaction Use":["交互引用"],"Interaction Operand":["交互操作数"],"Synchronous Message":["同步消息"],"Asynchronous Message":["异步消息"],"Async Message":["异步消息"],"Reply Message":["返回消息"],"Create Message":["创建消息"],"Delete Message":["删除消息"],"Self Message":["自身消息"],"Found Message":["发现消息"],"Lost Message":["丢失消息"],"Activation":["激活"],"Endpoint":["端点"],"Gate":["门"],"Continuation":["延续"],"State Invariant":["状态不变式"],"Time Constraint":["时间约束"],"Duration Constraint":["持续时间约束"],"State Machine":["状态机"],"Region":["区域"],"Pseudostate":["伪状态"],"Initial State":["初始状态"],"Final State":["终止状态"],"Choice":["选择"],"Junction":["连接点"],"Join":["汇合"],"Fork":["分叉"],"Entry Point":["入口点"],"Exit Point":["出口点"],"Shallow History":["浅历史"],"Deep History":["深历史"],"Terminate":["终止"],"Trigger":["触发器"],"Guard":["守卫条件"],"Effect":["效果"],"Event":["事件"],"Activity":["活动"],"Action":["动作"],"Initial Node":["初始节点"],"Activity Final Node":["活动终止节点"],"Flow Final Node":["流终止节点"],"Control Flow":["控制流"],"Object Flow":["对象流"],"Object Node":["对象节点"],"Activity Partition":["活动分区"],"Swimlane":["泳道"],"Input Pin":["输入引脚"],"Output Pin":["输出引脚"],"Send Signal Action":["发送信号动作"],"Accept Event Action":["接收事件动作"],"Structured Activity Node":["结构化活动节点"],"Interruptible Activity Region":["可中断活动区域"],"Expansion Region":["扩展区域"],"Expansion Node":["扩展节点"],"Device":["设备"],"Execution Environment":["执行环境"],"Deployment":["部署"],"Communication Path":["通信路径"],"Manifestation":["显现"],"Information Flow":["信息流"],"Information Item":["信息项"],"Package Import":["包导入"],"Package Merge":["包合并"],"Element Import":["元素导入"],"Metaclass":["元类"],"Extension":["扩展"],"Requirement":["需求"],"Block":["块"],"Value Type":["值类型"],"Constraint Block":["约束块"],"Item Flow":["项流"],"Satisfy":["满足"],"Verify":["验证"],"Refine":["细化"],"Trace":["追踪"],"Data Model":["数据模型"],"Column":["列"],"Relationship":["关系"],"One to One":["一对一"],"One to Many":["一对多"],"Many to Many":["多对多"],"Flowchart":["流程图"],"Process":["处理过程"],"Decision":["判断"],"Terminator":["起止符"],"Predefined Process":["预定义过程"],"Document":["文档"],"Database":["数据库"],"Data Store":["数据存储"],"Data Flow":["数据流"],"External Entity":["外部实体"],"Mind Map":["思维导图"],"Topic":["主题"],"Subtopic":["子主题"],"Task":["任务"],"Start Event":["开始事件"],"End Event":["结束事件"],"Exclusive Gateway":["排他网关"],"Parallel Gateway":["并行网关"],"Sequence Flow":["顺序流"],"Message Flow":["消息流"],"Pool":["池"],"Lane":["泳道"],"Person":["人员"],"Software System":["软件系统"],"Container":["容器"]},"version":"1.0.1"}
const entries = Object.entries(terms)
const values = object => Object.values(object || {})
const clean = text => String(text || '').replace(/[<>&"'\u0000-\u001f]/g, ' ').trim()
const compact = s => String(s || '').toLowerCase().replace(/[\s_()\-·]/g, '')
const labels = Object.create(null)
for (const [en, [zh]] of entries) labels[compact(en)] = zh
function label(value) {
  const name = clean(value)
  return labels[compact(name)] || labels[compact(name).replace(/^(uml|sysml|erd|bpmn|dfd|fc|mm|c4)/, '')] || name
}
const info = message => app.dialogs.showInfoDialog(message)
const hostMajor = () => parseInt(String(app.version), 10)
let active = false

async function ask(prompt) {
  const answer = await app.dialogs.showInputDialog(prompt)
  return answer && answer.buttonId === 'ok' ? compact(answer.returnValue) : ''
}
async function choose(prompt, options) {
  if (!options.length) return
  if (typeof app.dialogs.showSelectDropdownDialog !== 'function') {
    await info('当前版本不支持下拉选择，请使用中文菜单。')
    return
  }
  const answer = await app.dialogs.showSelectDropdownDialog(prompt, options)
  if (!answer || answer.buttonId !== 'ok') return
  const value = String(answer.returnValue)
  if (options.some(o => o.value === value)) return value
}

async function lookup() {
  const query = await ask('输入中文或英文术语，例如“多重性”“时序图”或“Composition”')
  if (!query) return
  const exact = [], partial = [], notes = []
  for (const [en, [zh, note]] of entries) {
    const a = compact(en), b = compact(zh)
    const item = { text: zh + ' · ' + en, note }
    if (a === query || b === query) exact.push(item)
    else if (a.includes(query) || b.includes(query)) partial.push(item)
    else if (note && compact(note).includes(query)) notes.push(item)
  }
  const matches = exact.concat(partial, notes)
  if (!matches.length) return info('没有匹配项，请尝试更短的关键词。')
  let index = '0'
  if (!exact.length && matches.length > 1) {
    index = await choose('选择术语', matches.map((m, i) => ({ text: m.text, value: String(i) })))
  }
  if (index === undefined) return
  const term = matches[Number(index)]
  return info(term.text + (term.note ? '\n\n' + term.note : ''))
}

function className(obj) {
  if (!obj) return ''
  return typeof obj.getClassName === 'function' ? obj.getClassName() : obj._type || ''
}

function inspect() {
  const item = app.selections && app.selections.getSelected()
  if (!item) return info('请先在模型浏览器或图中选中一个元素。')
  const type = className(item)
  const translated = label(type) || '模型元素'
  const match = entries.find(([en, pair]) => pair[0] === translated && pair[1])
  const lines = [translated + (translated !== type && type ? ' · ' + clean(type) : '')]
  if (match) lines.push(match[1][1])
  const visibility = { public: '公有 (+)', private: '私有 (-)', protected: '受保护 (#)', package: '包内 (~)' }
  if (Object.prototype.hasOwnProperty.call(visibility, item.visibility)) lines.push('可见性　' + visibility[item.visibility])
  for (const [key, title] of [['isAbstract', '抽象'], ['isStatic', '静态'], ['isReadOnly', '只读']]) {
    if (typeof item[key] === 'boolean') lines.push(title + '　' + (item[key] ? '是' : '否'))
  }
  for (const [key, title] of [['attributes', '属性'], ['operations', '操作'], ['parameters', '参数']]) {
    if (Array.isArray(item[key])) lines.push(title + '　' + item[key].length + ' 项')
  }
  return info(lines.join('\n'))
}

async function tool() {
  const box = app.toolbox
  if (!box || typeof box.selectItem !== 'function') return info('当前版本未提供工具选择接口。')
  const diagram = app.diagrams.getCurrentDiagram()
  if (!diagram) return info('请先打开一张图。')
  const type = className(diagram)
  const items = box.items || {}
  const allTools = values(items).filter(i => i && i.id)
  const groups = []
  for (const g of values(box.groups)) {
    const types = values(g.diagramTypes || g['diagram-types']).map(t => typeof t === 'string' ? t : t && t.name).filter(Boolean)
    if (type && types.length && !types.includes(type)) {
      const meta = app.metamodels
      if (!meta || !meta.isKindOf || !types.some(t => meta.isKindOf(type, t))) continue
    }
    // 4–7 store groupId on each item. 8 stores items on the group.
    const listed = values(g.items).map(i => typeof i === 'string' ? items[i] : i).filter(i => i && i.id)
    const members = listed.length ? listed : allTools.filter(i => i.groupId === g.id)
    if (members.length) groups.push({ title: label(g.label || g.title || g.id), members })
  }
  if (!groups.length && !values(box.groups).length && allTools.length) groups.push({ title: '绘图工具', members: allTools })
  if (!groups.length) return info('当前图没有可用工具。')
  const groupOptions = groups.map((g, i) => ({ text: g.title, value: String(i) }))
  groupOptions.push({ text: '切回选择指针', value: 'pointer' })
  const group = await choose('选择工具组', groupOptions)
  if (group === undefined) return
  if (group === 'pointer') return box.selectItem(null)
  const options = groups[Number(group)].members.map(i => ({
    text: label(i.label || i.title || i.id), value: String(i.id)
  }))
  const id = await choose('选择工具，然后在图中操作', options)
  if (id !== undefined) return box.selectItem(id)
}

function hasCommand(id) {
  if (typeof app.commands.getIds === 'function') return app.commands.getIds().includes(id)
  const map = app.commands.commands
  return !map || Object.prototype.hasOwnProperty.call(map, id)
}

async function execute(action) {
  const unavailable = () => info('当前版本或已启用的扩展不支持“' + action.label + '”。')
  let id = action.target
  if (id.startsWith('@')) {
    const diagram = id.slice(1)
    if (app.factory && app.factory.getDiagramIds && !app.factory.getDiagramIds().includes(diagram)) return unavailable()
    if (!hasCommand('factory:create-diagram')) return unavailable()
    return app.commands.execute('factory:create-diagram', { id: diagram })
  }
  if (hostMajor() < 8) {
    if (id === 'application:new') id = 'project:new'
    if (id === 'project:export-image') {
      const formats = ['png', 'jpeg', 'svg'].filter(f => hasCommand('project:export-diagram-to-' + f))
      if (!formats.length) return unavailable()
      const format = await choose('选择图片格式', formats.map(f => ({ text: f.toUpperCase(), value: f })))
      if (!format) return
      id = 'project:export-diagram-to-' + format
    }
  }
  if (!hasCommand(id)) return unavailable()
  return app.commands.execute(id)
}

async function find() {
  const query = await ask('输入操作，例如“导出”“类图”或“左对齐”')
  if (!query) return
  const matches = commands.filter(c => compact(c.section + c.label).includes(query) || compact(c.target).includes(query))
  if (!matches.length) return info('未找到操作。查询概念请使用“中英术语查询”。')
  const id = await choose('选择要执行的操作', matches.map(c => ({ text: c.section + '  ›  ' + c.label, value: c.command })))
  if (id) return execute(matches.find(c => c.command === id))
}

function help() {
  return info('中文助手 ' + version + '  ·  StarUML ' + clean(app.version) +
    '\n\n选中模型或包后，可从“添加 UML 图”创建图。打开图后用“中文工具箱”选择绘图工具。' +
    '\n选中元素可查看类型与常用属性。中英术语查询可离线使用。' +
    '\n\n公益倡议｜请勿商用，请勿加价转售或捆绑收费。\n这是自愿倡议，不构成许可条件。MIT 允许第三方商业使用和销售。\n非官方扩展，维护者免费提供、不以此营利。StarUML 授权另行适用。')
}

exports.init = function () {
  if (active || typeof app === 'undefined' || !/^[4-8]\./.test(String(app.version))) return
  active = true
  function bind(id, handler, title) {
    app.commands.register(id, async () => {
      try { return await handler() } catch (err) {
        return info('“' + title + '”未能完成。请检查当前图、选区、扩展和软件许可。')
      }
    }, '中文助手 › ' + title)
  }
  bind('cnhelper:find', find, '查找中文命令')
  bind('cnhelper:tool', tool, '中文工具箱')
  bind('cnhelper:inspect', inspect, '选中元素说明')
  bind('cnhelper:lookup', lookup, '中英术语查询')
  bind('cnhelper:help', help, '使用说明与许可')
  for (const action of commands) bind(action.command, () => execute(action), action.section + ' › ' + action.label)
}
