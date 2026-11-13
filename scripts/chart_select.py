"""Task-first chart proposals. Offline advisory reasoning, NOT automatic aesthetic approval.

FT supplies the nine analytical families. Specific safety conditions, recommendations
and implementation are Slide Master's own. Renderer availability never decides meaning.
Usage: python chart_select.py brief.json --out decision.json
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
TASK_FAMILY = {
 'rank_level':'ranking', 'rank_change':'ranking', 'time_trend':'time',
 'two_period_change':'time', 'distribution':'distribution', 'relationship':'correlation',
 'part_to_whole':'part_to_whole', 'deviation':'deviation', 'contribution':'part_to_whole',
 'spatial':'spatial', 'flow':'flow', 'conversion':'flow', 'target':'deviation', 'magnitude':'magnitude'
}
BOOLS = {'paired_observations','same_entities','same_cohort','nested_stages','links_observed',
 'additive_parts','components_disjoint','whole_defined','geography_matters','denominator_known',
 'has_hierarchy','multiple_units','irregular_time','forecast','intervals_available','comparison_compatible'}
INTS = {'period_count','series_count','category_count'}
FIELDS = {'task','question','data_state','sample_kind','metric_kind','direction','target','actual',
 'primary_measure','requested_chart','page_id'} | BOOLS | INTS
# These are candidate-to-internal-kind mappings, not success receipts.
KIND = {'ordered_bar':'bar','diverging_bar':'bar','line':'line','column':'column','bar':'bar',
 'scatter':'scatter','bubble':'bubble','bump':'bump','histogram':'histogram','boxplot':'distribution',
 'violin':'violin','strip_plot':'jitter','dumbbell':'dumbbell','bullet':'bullet',
 'waterfall':'waterfall','sankey':'sankey','funnel':'funnel','treemap':'treemap',
 'stacked':'stacked','doughnut':'doughnut','progress':'progress'}
COMPOSITIONS = {'small_multiples':['line'], 'two_period_points':['dumbbell'],
 'target_interval':['bullet'], 'stage_counts':['bar'], 'summary_table':[],
 'driver_comparison':['bar'], 'normalized_stacked':['stacked']}


def validate(request: dict) -> None:
 if not isinstance(request,dict): raise ValueError('Brief must be a JSON object')
 unknown=set(request)-FIELDS
 if unknown: raise ValueError('Unknown brief fields: '+', '.join(sorted(unknown)))
 if not isinstance(request.get('task'),str) or not request['task'].strip(): raise ValueError('task is required')
 for field in BOOLS:
  if field in request and request[field] is not None and not isinstance(request[field],bool):
   raise ValueError(field+' must be true/false/null, not a truthy string')
 for field in INTS:
  if field in request and (type(request[field]) is not int or request[field]<1): raise ValueError(field+' must be a positive integer')
 for field in ('actual','target'):
  if field in request and request[field] is not None and (type(request[field]) not in (int,float) or not math.isfinite(request[field])):
   raise ValueError(field+' must be finite or null')
 enums={'sample_kind':{'raw','quantiles','binned','mean_only','none'},
        'metric_kind':{'count','rate','continuous','ordinal'},
        'direction':{'higher','lower','range','neutral'},
        'data_state':{'observed','synthetic','unknown'}}
 for field,values in enums.items():
  if field in request and request[field] not in values: raise ValueError(field+' has unsupported value')


def implementation(chart: str) -> dict:
 """Read our own implementation registry without importing or running an engine."""
 registered=set()
 path=BASE/'scripts/engine.py'
 try:
  tree=ast.parse(path.read_text(encoding='utf-8-sig'))
  for node in tree.body:
   if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VECTOR_CHART_KINDS' for t in node.targets):
    value=node.value
    if isinstance(value,ast.Call) and value.args:
     registered.update(ast.literal_eval(value.args[0]))
 except (OSError,ValueError,SyntaxError,TypeError): pass
 native={'line','bar','column','pie','doughnut','area','scatter'}
 kind=KIND.get(chart)
 if chart in COMPOSITIONS:
  state='composition_required'; route='native_components'; components=COMPOSITIONS[chart]
 elif kind in registered:
  state='registered_not_validated'; route='editable_vector'; components=[kind]
 elif kind in native:
  state='registered_not_validated'; route='office_chart'; components=[kind]
 else:
  state='custom_design_required'; route='not_implemented_by_this_selector'; components=[]
 return {'state':state,'route':route,'component_kinds':components,
         'render_check':'not_run','data_edit_check':'not_run',
         'note':'Registration is not evidence that this dataset or the generated chart has passed rendering/edit tests.'}


def select(request: dict) -> dict:
 validate(request)
 catalog=json.loads((BASE/'assets/visual-vocabulary.json').read_text(encoding='utf-8-sig'))
 task=request['task']; family=TASK_FAMILY.get(task)
 out={'schema':'slide-master/chart-decision-v1','task':task,'family':family,
      'input_sha256':hashlib.sha256(json.dumps(request,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
      'evidence_state':request.get('data_state','unknown'),'status':'proposed',
      'recommendations':[],'rejected':[],'warnings':[],
      'visual_constraints':catalog['default_visual_constraints'],
      'reference_source':catalog['source'],'limits':['Uses declared metadata, not automatic inspection of raw observations.',
       'Recommendations require author judgment; no visual quality score or market ranking is implied.']}
 def add(chart,why,*checks):
  out['recommendations'].append({'chart':chart,'reason':why,'checks':list(checks),'implementation':implementation(chart)})
 def reject(chart,reason): out['rejected'].append({'chart':chart,'reason':reason})
 def warn(text): out['warnings'].append(text)
 n=request.get('series_count',1); periods=request.get('period_count')
 if family is None:
  out['status']='needs_design_judgment'
  warn('未识别阅读任务。保持自定义表达入口；不得因为组件库缺少类型而静默改成折线图。')
 elif task=='rank_level':
  add('ordered_bar','当前大小排序需要共同零基线与直接标签。','按真实数值排序；保留自然类别次序的例外','不把名次差当作数值差')
  reject('bump','只有一期排名，没有跨期名次变化证据。')
 elif task=='rank_change':
  if periods is None or periods<2 or request.get('same_entities') is not True:
   add('ordered_bar','先呈现可核实的一期排序，尚不能把不同对象接成名次轨迹。','补齐时期与对象身份')
   reject('bump','需要跨期同一对象身份及至少两个时期。'); out['status']='conditional'
  else:
   add('slope' if periods==2 else 'bump','以位置表达同一对象的名次变化，而非误用营业额大小轴。','1名在上；期中缺失不跨空白连线','同时保留实际值或可查表格')
   reject('line','普通连续数值趋势轴容易把名次误读为数量差距。')
 elif task in ('time_trend','two_period_change'):
  if periods is None or periods<2:
   add('summary_table','时间点不足，不能凭单期画趋势。','补齐实际期间');out['status']='conditional'
  elif request.get('forecast'):
   if request.get('intervals_available') is True:
    add('fan','预测需同时展示中心估计与区间。','标明预测起点、区间含义和方法；不把区间当保证')
   else:
    add('line','仅画明确标注的点预测，不能编造不确定性带。','预测与实测分开编码');reject('fan','没有真实区间估计。')
  elif request.get('multiple_units') is True or n>4:
   add('small_multiples','对齐时间轴分别观察序列，避免双轴人为制造同步。','同单位比较使用共享轴域；不同单位明确标注','主要发现就近注释')
   reject('combo','默认不通过调节两根纵轴来强调相关性。')
  elif periods==2 or task=='two_period_change':
   if request.get('same_entities') is True:
    add('dumbbell','同一对象两期的起止值和差距是主要比较。','两端单位与范围一致；缺失配对不造连线')
   else:
    add('two_period_points','两期水平可以并列，是否同一批对象仍待核。','不声称同店或个体变化');out['status']='conditional'
  else:
   add('line','连续时间序列以真实日期位置表达变化。','缺期断线；不平滑掩盖异常；展示足够上下文')
  if request.get('irregular_time'):warn('不等距时间必须按真实日期映射；当前普通类别轴不能自动保证这一点，须另验或改用定量时间轴。')
 elif task=='distribution':
  sample=request.get('sample_kind','none')
  if sample=='raw':
   add('histogram','可用原始样本核算频数和分布形态。','披露分箱规则、样本量和缺失','比较组共享分箱边界')
   add('boxplot','多个组可用摘要比较中位数与离散程度。','明确四分位算法、须线规则和异常值定义')
   add('violin','原始样本支持密度估计时可辅助观察多峰结构。','披露核密度带宽；小样本优先散点，不伪造分布')
  elif sample=='quantiles':add('boxplot','已给摘要统计，只呈现已知分位信息。','缺须线、样本量时如实说明，不补出异常点')
  elif sample=='binned':add('histogram','已知分箱计数可显示频数，不能还原单个观测。','不等宽分箱使用频数密度，使面积与频数对应')
  else:
   add('summary_table','均值或单个总数不能证明分布。','列出已知均值并要求样本或分位摘要')
   reject('violin','没有观测值或可核实密度，禁止生成漂亮但虚构的形态。')
   reject('boxplot','均值不能推导中位数、四分位和须线。');out['status']='conditional'
 elif task=='relationship':
  if request.get('paired_observations') is True:
   add('scatter','同一对象的成对观测用共同位置展示关联。','检查量纲、范围、异常点及样本量','相关不等于因果')
  else:
   add('summary_table','未确认配对观察，不能将独立汇总数拼成相关。','补齐对象配对数据');reject('scatter','缺少成对记录。');out['status']='conditional'
 elif task=='part_to_whole':
  denominator_unknown=(('denominator_known' in request and request['denominator_known'] is not True)
                       or (request.get('metric_kind')=='rate' and request.get('denominator_known') is not True))
  if denominator_unknown:
   add('summary_table' if request.get('metric_kind')=='rate' else 'ordered_bar','分母明确待核，保留已有读数，不把它编码为确定份额。','百分比注明原稿值、分母待核；数量保留原单位')
   for chart in ('stacked','treemap','doughnut'):reject(chart,'分母明确未知，不能绘制确定性构成。')
   out['status']='conditional'
  elif request.get('components_disjoint') is True and request.get('whole_defined') is True:
   add('treemap' if request.get('has_hierarchy') else 'stacked','整体和互斥部分已定义，表达构成关系。','校验部分合计与分母；重点比较某分项时改用共同基线条形')
   add('doughnut','构成概览可用环形强调总体与关键份额；是否适配不由类别数单独决定。','直接标注类别和占比；核对小扇区与标签可读性；不用于正负混合','相近份额的精确比较优先共同基线编码')
  else:
   add('ordered_bar','先比较各项大小，不暗示相加等于100%。','披露重叠或未知分母')
   reject('doughnut','整体或互斥关系没有确认，不能作份额。');out['status']='conditional'
 elif task=='contribution':
  if request.get('additive_parts') is True:
   add('waterfall','已定义可加总增减项，可以完整解释起点到终点。','起点+变化=终点；连接线落在累计值','乘法拆解说明顺序/交互分摊，不冒称唯一因果归因')
  else:
   add('driver_comparison','先并列驱动变量，尚不能画成已经解释完毕的增量。','补充可勾稽分解及交互项')
   reject('waterfall','未证明各项可加总。');out['status']='conditional'
 elif task=='deviation':
  add('diverging_bar','围绕明确基准展示差异的方向与大小。','写明0是目标差还是实际值；条长从偏差零线起','正负用方向和标签双重表达，不只靠颜色')
 elif task=='magnitude':
  add('bar','用共同基线的长度表达精确大小。','数值轴包含零；直接标注重要值')
 elif task=='spatial':
  if request.get('geography_matters') is not True:
   add('ordered_bar','比较地区业绩不一定需要地图；条形更便于精确读差。','保持地区身份与单位');reject('choropleth','地理关系不是已确认的阅读任务。')
  elif request.get('metric_kind')=='rate' and request.get('denominator_known') is True:
   add('choropleth','比率与地理区域关系是主要证据。','校验分母、边界版本、分类阈值和缺失状态')
  elif request.get('metric_kind')=='count':
   add('proportional_symbol_map','总量用按数值映射的符号面积，避免区域面积替代数量。','符号面积而非半径随值变化；密集点处理遮挡')
   reject('choropleth','未标准化总量直接填色容易混淆地区大小与强度。')
  else:
   add('summary_table','空间指标和分母不足，保留已有事实而不自动填色。','核实指标/地理边界');out['status']='conditional'
 elif task=='flow':
  if request.get('links_observed') is True:
   add('sankey','已知源—目的记录可以表达真实流量。','边宽按同一单位；核验流入流出或注明外部源汇','边际总量不能推算迁移矩阵')
  else:
   add('stage_counts','只比较各阶段已有数量，不虚构对象之间的转移。','不计算未经证实的迁移率')
   reject('sankey','没有源—目的观察；同样的边际总量可对应多种流向。');out['status']='conditional'
 elif task=='conversion':
  if request.get('same_cohort') is True and request.get('nested_stages') is True:
   add('funnel','同队列、嵌套阶段可以表达转化与流失。','窗口一致、去重一致、分母一致；校验阶段包含关系')
  else:
   add('stage_counts','阶段事件数可展示规模，不能自动解释为同批客户转化。','保留原单位和时间窗口')
   reject('funnel','缺同队列及阶段嵌套证据，不能制造递减形状。');out['status']='conditional'
 elif task=='target':
  direction=request.get('direction'); actual=request.get('actual'); target=request.get('target')
  compatible=request.get('comparison_compatible')
  if compatible is False or request.get('multiple_units') is True:
   add('summary_table','实际与目标口径不可比，分别呈现原值，不计算进度或偏差。','核对单位、期间、对象范围与目标定义')
   for chart in ('progress','doughnut','bullet','target_interval'):reject(chart,'明确不可比或混合单位，不能共同编码实际与目标。')
   out['status']='conditional'
  elif direction=='range':add('target_interval','区间目标应显示是否落在允许区间，不套达成率。','需真实上下限')
  elif direction=='higher' and target is not None and target>0 and actual is not None and actual>=0:
   add('progress' if request.get('category_count',1)==1 else 'bullet','正向正目标可表示进度；多指标适合并列实际与目标。','超过100%如实标注，不裁掉超额；未完期间对照同期计划')
   if request.get('category_count',1)==1 and actual<=target:
    add('doughnut','单项合法完成率可用圆环概览进度，中心数字提供精确读数。','一圈为100%；同时给实际、目标、缺口与期间；按整页主次分配尺寸')
  else:
   add('bullet','直接展示实际与目标，更适合上限、负目标或未确认方向。','越低越好不等于实际/目标越高越好；缺数不画0')
   reject('doughnut','不对下限、上限、零负目标统一套完成百分比。')
  if compatible is None and request.get('multiple_units') is not True:
   out['status']='conditional'
   warn('实际与目标的单位、期间和范围可比性未确认；当前候选仅供条件选择，不代表已通过语义验证。')
 if family:
  out['reference_query']=next(x['reference_query'] for x in catalog['families'] if x['id']==family)
 requested=request.get('requested_chart')
 if requested and all(x['chart']!=requested for x in out['recommendations']):
  warn('用户指定图型 '+requested+' 与当前候选不一致；应解释适用条件，不静默替换。')
 candidates=[x['chart'] for x in out['recommendations']]
 out['selected']=requested if requested in candidates else candidates[0] if candidates else None
 return out


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('brief');p.add_argument('--out');a=p.parse_args()
 try: result=select(json.loads(Path(a.brief).read_text(encoding='utf-8-sig')))
 except (ValueError,OSError,json.JSONDecodeError) as e: p.exit(2,'Chart selection failed: '+str(e)+'\n')
 text=json.dumps(result,ensure_ascii=False,indent=2)
 if a.out: Path(a.out).write_text(text,encoding='utf-8')
 print(text)
if __name__=='__main__': main()
