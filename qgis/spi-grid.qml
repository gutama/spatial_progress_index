<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.40.0" styleCategories="Symbology|Labeling|Fields">
  <renderer-v2 type="graduatedSymbol" attr="spi" graduatedMethod="GraduatedColor" symbollevels="0" forceraster="0" enableorderby="0">
    <ranges>
      <range lower="0" upper="40" symbol="0" label="Rendah (0–40)" render="true"/>
      <range lower="40" upper="55" symbol="1" label="Menengah bawah (40–55)" render="true"/>
      <range lower="55" upper="70" symbol="2" label="Sedang (55–70)" render="true"/>
      <range lower="70" upper="85" symbol="3" label="Tinggi (70–85)" render="true"/>
      <range lower="85" upper="100" symbol="4" label="Sangat tinggi (85–100)" render="true"/>
    </ranges>
    <symbols>
      <symbol type="fill" name="0" alpha="0.9"><layer class="SimpleFill"><Option name="color" value="199,93,85,230"/><Option name="outline_color" value="255,255,255,255"/><Option name="outline_width" value="0.35"/></layer></symbol>
      <symbol type="fill" name="1" alpha="0.9"><layer class="SimpleFill"><Option name="color" value="233,139,101,230"/><Option name="outline_color" value="255,255,255,255"/><Option name="outline_width" value="0.35"/></layer></symbol>
      <symbol type="fill" name="2" alpha="0.9"><layer class="SimpleFill"><Option name="color" value="239,198,111,230"/><Option name="outline_color" value="255,255,255,255"/><Option name="outline_width" value="0.35"/></layer></symbol>
      <symbol type="fill" name="3" alpha="0.9"><layer class="SimpleFill"><Option name="color" value="104,190,167,230"/><Option name="outline_color" value="255,255,255,255"/><Option name="outline_width" value="0.35"/></layer></symbol>
      <symbol type="fill" name="4" alpha="0.9"><layer class="SimpleFill"><Option name="color" value="8,127,120,230"/><Option name="outline_color" value="255,255,255,255"/><Option name="outline_width" value="0.35"/></layer></symbol>
    </symbols>
    <source-symbol><symbol type="fill" name="0"><layer class="SimpleFill"><Option name="color" value="104,190,167,230"/><Option name="outline_color" value="255,255,255,255"/></layer></symbol></source-symbol>
    <mode name="equal"/>
    <rotation/>
    <sizescale/>
  </renderer-v2>
  <labeling type="simple">
    <settings>
      <text-style fieldName="cell_id" isExpression="0" fontFamily="Noto Sans" fontSize="8" textColor="16,47,103,255"/>
      <text-format wrapChar="" autoWrapLength="0" useMaxLineLengthForAutoWrap="1"/>
      <placement placement="1" centroidInside="1" fitInPolygonOnly="1"/>
      <rendering scaleVisibility="1" minimumScale="0" maximumScale="150000"/>
    </settings>
  </labeling>
  <fieldConfiguration>
    <field name="cell_id"><editWidget type="TextEdit"/></field>
    <field name="zone"><editWidget type="TextEdit"/></field>
    <field name="name"><editWidget type="TextEdit"/></field>
    <field name="population"><editWidget type="Range"/></field>
    <field name="spi"><editWidget type="Range"/></field>
  </fieldConfiguration>
</qgis>
