# 四类新内容：通用迁移样例

全部内容为合成或示意资料。产品图像为本任务原创AI图像，非真实量产产品；不分发字体。

从技能根目录构建：

```powershell
python scripts/build.py examples/general-transfer/input.json --out <输出目录> --pptx
```

四页分别检验产品图像与原生文字、编辑式规范说明、精确矢量瀑布图、原生Excel图表与关联文字/进度绑定。text_group与contour在同一编译链展开，不依赖任何外部PPT Skill。

按当前内容选择字体角色。示例字体需在目标机器存在；替换字体后必须重看实际PowerPoint。没有静默缩字。

修改第四页的嵌入Excel，保存并关闭PPT，然后运行：

```powershell
python scripts/chart_bindings.py <改数后的PPTX> --out <新PPTX> --report <回执JSON>
```

此工具读取PPTX内的绑定声明，不要求业务专用脚本，也不按第几页定位。须另有`openpyxl`以读取嵌入工作簿，本机已具备；不自动安装。图外文字/形状的刷新是显式动作，不是PowerPoint宏或自动事件。

概念产品素材指纹、标题原生性与安全区通过layer_contract声明；主张通过content_contract声明来源和支持对象。这些检查不等于自动审美评分。来源、比较与图形必须在实际输出中再次检查。
