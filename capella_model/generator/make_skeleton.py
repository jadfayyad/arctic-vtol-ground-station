"""Write an empty Capella 7.1 project (all Arcadia layers, no content)."""
import os
import sys
import uuid

NAME = sys.argv[2] if len(sys.argv) > 2 else "NSR_UGS"
OUT = os.path.join(sys.argv[1], NAME)
os.makedirs(OUT, exist_ok=True)


def u():
    return str(uuid.uuid4())


def su():  # sirius-style uid
    return "_" + uuid.uuid4().hex[:22]


I = {k: u() for k in """proj se oa oa_actpkg oa_rootact oa_cappkg oa_ifpkg oa_datapkg oa_rolepkg oa_entpkg
sa sa_fpkg sa_rootf sa_rootf_r sa_cappkg sa_ifpkg sa_datapkg sa_cpkg sa_part sa_sys sa_mispkg sa_oar
la la_fpkg la_rootf la_rootf_r la_cappkg la_ifpkg la_datapkg la_cpkg la_part la_sys la_sys_r la_sar
pa pa_fpkg pa_rootf pa_rootf_r pa_cappkg pa_ifpkg pa_datapkg pa_cpkg pa_part pa_sys pa_sys_r pa_lar
epbs epbs_cappkg epbs_cipkg epbs_part epbs_ci epbs_par
mi ps afm afm_vp""".split()}

NS = {
    "libraries": "http://www.polarsys.org/capella/common/libraries/7.0.0",
    "org.polarsys.capella.core.data.capellacommon": "http://www.polarsys.org/capella/core/common/7.0.0",
    "org.polarsys.capella.core.data.capellacore": "http://www.polarsys.org/capella/core/core/7.0.0",
    "org.polarsys.capella.core.data.capellamodeller": "http://www.polarsys.org/capella/core/modeller/7.0.0",
    "org.polarsys.capella.core.data.cs": "http://www.polarsys.org/capella/core/cs/7.0.0",
    "org.polarsys.capella.core.data.ctx": "http://www.polarsys.org/capella/core/ctx/7.0.0",
    "org.polarsys.capella.core.data.epbs": "http://www.polarsys.org/capella/core/epbs/7.0.0",
    "org.polarsys.capella.core.data.fa": "http://www.polarsys.org/capella/core/fa/7.0.0",
    "org.polarsys.capella.core.data.information": "http://www.polarsys.org/capella/core/information/7.0.0",
    "org.polarsys.capella.core.data.information.datatype": "http://www.polarsys.org/capella/core/information/datatype/7.0.0",
    "org.polarsys.capella.core.data.information.datavalue": "http://www.polarsys.org/capella/core/information/datavalue/7.0.0",
    "org.polarsys.capella.core.data.interaction": "http://www.polarsys.org/capella/core/interaction/7.0.0",
    "org.polarsys.capella.core.data.la": "http://www.polarsys.org/capella/core/la/7.0.0",
    "org.polarsys.capella.core.data.oa": "http://www.polarsys.org/capella/core/oa/7.0.0",
    "org.polarsys.capella.core.data.pa": "http://www.polarsys.org/capella/core/pa/7.0.0",
    "org.polarsys.capella.core.data.pa.deployment": "http://www.polarsys.org/capella/core/pa/deployment/7.0.0",
    "re": "http://www.polarsys.org/capella/common/re/7.0.0",
}
xmlns = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items())
C = "org.polarsys.capella.core.data."
STATUS = ["DRAFT", "TO BE REVIEWED", "TO BE DISCUSSED", "REWORK NECESSARY",
          "UNDER REWORK", "REVIEWED", "TODO"]
literals = "\n".join(
    f'    <ownedLiterals xsi:type="{C}capellacore:EnumerationPropertyLiteral" id="{u()}" name="{s}"/>'
    for s in STATUS)

capella = f'''<?xml version="1.0" encoding="UTF-8"?>

<!--Capella_Version_7.1.0-->
<{C}capellamodeller:Project xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" {xmlns} id="{I['proj']}" name="{NAME}">
  <ownedExtensions xsi:type="libraries:ModelInformation" id="{I['mi']}"/>
  <ownedEnumerationPropertyTypes xsi:type="{C}capellacore:EnumerationPropertyType" id="{I['ps']}" name="ProgressStatus">
{literals}
  </ownedEnumerationPropertyTypes>
  <ownedModelRoots xsi:type="{C}capellamodeller:SystemEngineering" id="{I['se']}" name="{NAME}">
    <ownedArchitectures xsi:type="{C}oa:OperationalAnalysis" id="{I['oa']}" name="Operational Analysis">
      <ownedFunctionPkg xsi:type="{C}oa:OperationalActivityPkg" id="{I['oa_actpkg']}" name="Operational Activities">
        <ownedOperationalActivities xsi:type="{C}oa:OperationalActivity" id="{I['oa_rootact']}" name="Root Operational Activity"/>
      </ownedFunctionPkg>
      <ownedAbstractCapabilityPkg xsi:type="{C}oa:OperationalCapabilityPkg" id="{I['oa_cappkg']}" name="Operational Capabilities"/>
      <ownedInterfacePkg xsi:type="{C}cs:InterfacePkg" id="{I['oa_ifpkg']}" name="Interfaces"/>
      <ownedDataPkg xsi:type="{C}information:DataPkg" id="{I['oa_datapkg']}" name="Data"/>
      <ownedRolePkg xsi:type="{C}oa:RolePkg" id="{I['oa_rolepkg']}" name="Roles"/>
      <ownedEntityPkg xsi:type="{C}oa:EntityPkg" id="{I['oa_entpkg']}" name="Operational Entities"/>
    </ownedArchitectures>
    <ownedArchitectures xsi:type="{C}ctx:SystemAnalysis" id="{I['sa']}" name="System Analysis">
      <ownedFunctionPkg xsi:type="{C}ctx:SystemFunctionPkg" id="{I['sa_fpkg']}" name="System Functions">
        <ownedSystemFunctions xsi:type="{C}ctx:SystemFunction" id="{I['sa_rootf']}" name="Root System Function">
          <ownedFunctionRealizations xsi:type="{C}fa:FunctionRealization" id="{I['sa_rootf_r']}" targetElement="#{I['oa_rootact']}" sourceElement="#{I['sa_rootf']}"/>
        </ownedSystemFunctions>
      </ownedFunctionPkg>
      <ownedAbstractCapabilityPkg xsi:type="{C}ctx:CapabilityPkg" id="{I['sa_cappkg']}" name="Capabilities"/>
      <ownedInterfacePkg xsi:type="{C}cs:InterfacePkg" id="{I['sa_ifpkg']}" name="Interfaces"/>
      <ownedDataPkg xsi:type="{C}information:DataPkg" id="{I['sa_datapkg']}" name="Data"/>
      <ownedSystemComponentPkg xsi:type="{C}ctx:SystemComponentPkg" id="{I['sa_cpkg']}" name="Structure">
        <ownedParts xsi:type="{C}cs:Part" id="{I['sa_part']}" name="System" abstractType="#{I['sa_sys']}"/>
        <ownedSystemComponents xsi:type="{C}ctx:SystemComponent" id="{I['sa_sys']}" name="System"/>
      </ownedSystemComponentPkg>
      <ownedMissionPkg xsi:type="{C}ctx:MissionPkg" id="{I['sa_mispkg']}" name="Missions"/>
      <ownedOperationalAnalysisRealizations xsi:type="{C}ctx:OperationalAnalysisRealization" id="{I['sa_oar']}" targetElement="#{I['oa']}" sourceElement="#{I['sa']}"/>
    </ownedArchitectures>
    <ownedArchitectures xsi:type="{C}la:LogicalArchitecture" id="{I['la']}" name="Logical Architecture">
      <ownedFunctionPkg xsi:type="{C}la:LogicalFunctionPkg" id="{I['la_fpkg']}" name="Logical Functions">
        <ownedLogicalFunctions xsi:type="{C}la:LogicalFunction" id="{I['la_rootf']}" name="Root Logical Function">
          <ownedFunctionRealizations xsi:type="{C}fa:FunctionRealization" id="{I['la_rootf_r']}" targetElement="#{I['sa_rootf']}" sourceElement="#{I['la_rootf']}"/>
        </ownedLogicalFunctions>
      </ownedFunctionPkg>
      <ownedAbstractCapabilityPkg xsi:type="{C}la:CapabilityRealizationPkg" id="{I['la_cappkg']}" name="Capabilities"/>
      <ownedInterfacePkg xsi:type="{C}cs:InterfacePkg" id="{I['la_ifpkg']}" name="Interfaces"/>
      <ownedDataPkg xsi:type="{C}information:DataPkg" id="{I['la_datapkg']}" name="Data"/>
      <ownedLogicalComponentPkg xsi:type="{C}la:LogicalComponentPkg" id="{I['la_cpkg']}" name="Structure">
        <ownedParts xsi:type="{C}cs:Part" id="{I['la_part']}" name="Logical System" abstractType="#{I['la_sys']}"/>
        <ownedLogicalComponents xsi:type="{C}la:LogicalComponent" id="{I['la_sys']}" name="Logical System">
          <ownedComponentRealizations xsi:type="{C}cs:ComponentRealization" id="{I['la_sys_r']}" targetElement="#{I['sa_sys']}" sourceElement="#{I['la_sys']}"/>
        </ownedLogicalComponents>
      </ownedLogicalComponentPkg>
      <ownedSystemAnalysisRealizations xsi:type="{C}la:SystemAnalysisRealization" id="{I['la_sar']}" targetElement="#{I['sa']}" sourceElement="#{I['la']}"/>
    </ownedArchitectures>
    <ownedArchitectures xsi:type="{C}pa:PhysicalArchitecture" id="{I['pa']}" name="Physical Architecture">
      <ownedFunctionPkg xsi:type="{C}pa:PhysicalFunctionPkg" id="{I['pa_fpkg']}" name="Physical Functions">
        <ownedPhysicalFunctions xsi:type="{C}pa:PhysicalFunction" id="{I['pa_rootf']}" name="Root Physical Function">
          <ownedFunctionRealizations xsi:type="{C}fa:FunctionRealization" id="{I['pa_rootf_r']}" targetElement="#{I['la_rootf']}" sourceElement="#{I['pa_rootf']}"/>
        </ownedPhysicalFunctions>
      </ownedFunctionPkg>
      <ownedAbstractCapabilityPkg xsi:type="{C}la:CapabilityRealizationPkg" id="{I['pa_cappkg']}" name="Capabilities"/>
      <ownedInterfacePkg xsi:type="{C}cs:InterfacePkg" id="{I['pa_ifpkg']}" name="Interfaces"/>
      <ownedDataPkg xsi:type="{C}information:DataPkg" id="{I['pa_datapkg']}" name="Data"/>
      <ownedPhysicalComponentPkg xsi:type="{C}pa:PhysicalComponentPkg" id="{I['pa_cpkg']}" name="Structure">
        <ownedParts xsi:type="{C}cs:Part" id="{I['pa_part']}" name="Physical System" abstractType="#{I['pa_sys']}"/>
        <ownedPhysicalComponents xsi:type="{C}pa:PhysicalComponent" id="{I['pa_sys']}" name="Physical System">
          <ownedComponentRealizations xsi:type="{C}cs:ComponentRealization" id="{I['pa_sys_r']}" targetElement="#{I['la_sys']}" sourceElement="#{I['pa_sys']}"/>
        </ownedPhysicalComponents>
      </ownedPhysicalComponentPkg>
      <ownedLogicalArchitectureRealizations xsi:type="{C}pa:LogicalArchitectureRealization" id="{I['pa_lar']}" targetElement="#{I['la']}" sourceElement="#{I['pa']}"/>
    </ownedArchitectures>
    <ownedArchitectures xsi:type="{C}epbs:EPBSArchitecture" id="{I['epbs']}" name="EPBS Architecture">
      <ownedAbstractCapabilityPkg xsi:type="{C}la:CapabilityRealizationPkg" id="{I['epbs_cappkg']}" name="Capabilities"/>
      <ownedConfigurationItemPkg xsi:type="{C}epbs:ConfigurationItemPkg" id="{I['epbs_cipkg']}" name="Structure">
        <ownedParts xsi:type="{C}cs:Part" id="{I['epbs_part']}" name="System" abstractType="#{I['epbs_ci']}"/>
        <ownedConfigurationItems xsi:type="{C}epbs:ConfigurationItem" id="{I['epbs_ci']}" name="System"/>
      </ownedConfigurationItemPkg>
      <ownedPhysicalArchitectureRealizations xsi:type="{C}epbs:PhysicalArchitectureRealization" id="{I['epbs_par']}" targetElement="#{I['pa']}" sourceElement="#{I['epbs']}"/>
    </ownedArchitectures>
  </ownedModelRoots>
</{C}capellamodeller:Project>
'''

afm = f'''<?xml version="1.0" encoding="UTF-8"?>
<metadata:Metadata xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:metadata="http://www.polarsys.org/kitalpha/ad/metadata/1.0.0" id="{I['afm']}">
  <viewpointReferences id="{I['afm_vp']}" vpId="org.polarsys.capella.core.viewpoint" version="7.1.0"/>
</metadata:Metadata>
'''

VP = "platform:/plugin/org.polarsys.capella.core.sirius.analysis/description/"
views = [
    VP + "common.odesign#//@ownedViewpoints[name='Common']",
    VP + "oa.odesign#//@ownedViewpoints[name='Operational%20Analysis']",
    VP + "context.odesign#//@ownedViewpoints[name='System%20Analysis']",
    VP + "logical.odesign#//@ownedViewpoints[name='Logical%20Architecture']",
    VP + "physical.odesign#//@ownedViewpoints[name='Physical%20Architecture']",
    VP + "EPBS.odesign#//@ownedViewpoints[name='EPBS%20architecture']",
    "platform:/plugin/org.polarsys.kitalpha.ad.integration.sirius/description/ad.odesign#//@ownedViewpoints[name='ad']",
]
vids = [su() for _ in views]
fname = NAME.replace(" ", "%20")
ownedviews = "\n".join(
    f'''    <ownedViews xmi:type="viewpoint:DView" uid="{vid}">
      <viewpoint xmi:type="description:Viewpoint" href="{href}"/>
    </ownedViews>''' for vid, href in zip(vids, views))
aird = f'''<?xml version="1.0" encoding="UTF-8"?>
<xmi:XMI xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:description="http://www.eclipse.org/sirius/description/1.1.0" xmlns:viewpoint="http://www.eclipse.org/sirius/1.1.0">
  <viewpoint:DAnalysis uid="{su()}" selectedViews="{' '.join(vids)}" version="15.4.1.202403191723">
    <semanticResources>{fname}.capella</semanticResources>
    <semanticResources>{fname}.afm</semanticResources>
{ownedviews}
  </viewpoint:DAnalysis>
</xmi:XMI>
'''

project = f'''<?xml version="1.0" encoding="UTF-8"?>
<projectDescription>
	<name>{NAME}</name>
	<comment></comment>
	<projects>
	</projects>
	<buildSpec>
	</buildSpec>
	<natures>
		<nature>org.polarsys.capella.project.nature</nature>
	</natures>
</projectDescription>
'''

for fn, txt in [(f"{NAME}.capella", capella), (f"{NAME}.afm", afm),
                (f"{NAME}.aird", aird), (".project", project)]:
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        f.write(txt)
print("skeleton written to", OUT)
