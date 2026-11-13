"""Real Bezier path export, coordinate correspondence and legacy compatibility."""
import copy,json,tempfile,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from pptx import Presentation
from pptx.oxml.ns import qn
from engine import component,path_commands,translate
from build import build,svg
from native_pptx import I

CURVE={'id':'curve','kind':'path','commands':[['M',70.25,100],['C',180,30,270,230,380,100],['Q',450,20,520,100]],'fill':None,'color':'#246B72','width':5}
CLOSED={'id':'panel','kind':'path','commands':[['M',0,0],['L',800,0],['C',650,180,950,500,800,900],['L',0,900],['Z']],'fill':'#DCECEF','color':'#DCECEF','width':1}
LEGACY={'id':'old','kind':'path','points':[[20,20],[40,20],[40,40]],'fill':'#666666','color':'#333333','width':1}

def demo_deck():
    return {'schema':'slide-master/v1','title':'Bezier route test','size':[1600,900],
      'sources':{'s':{'state':'illustrative','description':'Synthetic layout geometry, not data'}},
      'pages':[{'id':'p1','title':'True editable curves','source_ids':['s'],'notes':'Illustrative layout. Native cubic and quadratic paths.',
       'components':[{'id':'frame','type':'primitives','ops':[copy.deepcopy(CLOSED),copy.deepcopy(CURVE),copy.deepcopy(LEGACY),
       {'id':'title','kind':'text','text':'原生曲线｜曲面分栏与视觉引导','x':80,'y':240,'w':700,'h':80,'size':42,'color':'#173C42','bold':True},
       {'id':'body','kind':'text','text':'Cubic + Quadratic Bezier\n原生自由形状；不是采样折线','x':920,'y':330,'w':600,'h':160,'size':28,'color':'#173C42'}]}]}]}

class CurveExportTests(unittest.TestCase):
    def test_actual_build_curve_xml_and_coordinates(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);inp=root/'input.json';inp.write_text(json.dumps(demo_deck(),ensure_ascii=False),encoding='utf-8');build(inp,root/'out',True)
            xml=ET.fromstring((root/'out/page-01.svg').read_text(encoding='utf-8'))
            paths=xml.findall('{http://www.w3.org/2000/svg}path')
            self.assertEqual(len(paths),2);self.assertIn('C 180 30 270 230 380 100',paths[1].get('d'));self.assertIn('Q 450 20 520 100',paths[1].get('d'))
            self.assertEqual(len(xml.findall('{http://www.w3.org/2000/svg}polygon')),1)
            prs=Presentation(root/'out/slide-master-samples.pptx');sh=prs.slides[0].shapes[1]
            p=sh._element.find('.//'+qn('a:path'));self.assertEqual([e.tag.split('}')[-1] for e in p],['moveTo','cubicBezTo','quadBezTo'])
            for cmd,node in zip(CURVE['commands'],p):
                expected=[(I(cmd[i]),I(cmd[i+1])) for i in range(1,len(cmd),2)]
                actual=[(int(pt.get('x'))+sh.left,int(pt.get('y'))+sh.top) for pt in node]
                self.assertEqual(actual,expected)
            self.assertIsNotNone(prs.slides[0].shapes[0]._element.find('.//'+qn('a:close')))
            self.assertNotIn('cubicBezTo',prs.slides[0].shapes[2]._element.xml)
            self.assertIn('Illustrative layout',prs.slides[0].notes_slide.notes_text_frame.text)
            prs.save(root/'reopened.pptx');self.assertIn('cubicBezTo',Presentation(root/'reopened.pptx').slides[0].shapes[1]._element.xml)

    def test_invalid_commands_fail_before_export(self):
        bad=[[],[['L',1,2]],[['M',1,2],['Z']],[['M',1,2],['C',3,4]],
             [['M',0,0],['Q',1,2,float('nan'),4]],[['M',0,0],['X',1,2]],
             [['M',0,0],['L',True,2]],[['M',0,0],['L',1,float('inf')]],
             [['M',0,0],['L',1,2],['Z'],['L',3,4]]]
        for commands in bad:
            op={**CURVE,'commands':commands}
            with self.subTest(commands=commands),self.assertRaises(ValueError):component({'id':'x','type':'primitives','ops':[op]})
        with self.assertRaisesRegex(ValueError,'not both'):path_commands({**CURVE,'points':[[0,0],[1,1]]})
        with self.assertRaisesRegex(ValueError,'explicit Z'):path_commands({**CURVE,'fill':'#FFFFFF'})

    def test_translate_preserves_control_points_and_input(self):
        original=copy.deepcopy(CURVE);shifted=translate([CURVE],10,20)[0]
        self.assertEqual(shifted['commands'][1],['C',190,50,280,250,390,120])
        self.assertEqual(CURVE,original)
        self.assertEqual(translate([CLOSED],10,20)[0]['commands'][-1],['Z'])

    def test_multiple_closed_subpaths_are_explicit(self):
        op={**CLOSED,'commands':[['M',0,0],['L',10,10],['Z'],['M',20,20],['Q',25,15,30,20],['Z']]}
        self.assertEqual(path_commands(op),op['commands'])

if __name__=='__main__':unittest.main()
