"""Build editable draw.io diagrams and SVG views for the registration database."""
from pathlib import Path
import html
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
INK, BLUE, MINT = '#203047', '#edf3fa', '#eff8f5'


class Diagram:
    def __init__(self, name, width, height):
        self.name, self.width, self.height = name, width, height
        self.vertices, self.edges, self.geometry = [], [], {}

    def box(self, key, text, x, y, w, h, shape='rectangle', fill='white',
            size=23, bold=False, underline=False, color=INK, font='Arial'):
        self.geometry[key] = (x, y, w, h)
        self.vertices.append(dict(key=key, text=text, x=x, y=y, w=w, h=h,
                                  shape=shape, fill=fill, size=size, bold=bold,
                                  underline=underline, color=color, font=font))
        return key

    def text(self, key, text, x, y, w, h=35, size=22, bold=False):
        return self.box(key, text, x, y, w, h, 'text', 'none', size, bold)

    def edge(self, source, target, points, arrow=False):
        self.edges.append(dict(source=source, target=target, points=points, arrow=arrow))

    def svg(self):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" role="img" aria-labelledby="title">',
               f'<title id="title">{html.escape(self.name)}</title>',
               '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M1,1 L9,5 L1,9" fill="none" stroke="#456d99" stroke-width="1.6"/></marker></defs>',
               '<rect width="100%" height="100%" fill="white"/>']
        for edge in self.edges:
            pts = ' '.join(f'{x},{y}' for x, y in edge['points'])
            marker = ' marker-end="url(#arrow)"' if edge['arrow'] else ''
            color = '#456d99' if edge['arrow'] else INK
            out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.5"{marker}/>')
        for v in self.vertices:
            x, y, w, h = (v[k] for k in ('x', 'y', 'w', 'h'))
            style = f'fill="{v["fill"]}" stroke="{INK}" stroke-width="1.5"'
            if v['shape'] == 'ellipse':
                out.append(f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w/2}" ry="{h/2}" {style}/>')
            elif v['shape'] == 'rhombus':
                out.append(f'<polygon points="{x+w/2},{y} {x+w},{y+h/2} {x+w/2},{y+h} {x},{y+h/2}" {style}/>')
            elif v['shape'] != 'text':
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {style}/>')
            weight = 'bold' if v['bold'] else 'normal'
            decoration = 'underline' if v['underline'] else 'none'
            out.append(f'<text x="{x+w/2}" y="{y+h/2}" text-anchor="middle" dominant-baseline="central" font-family="{v["font"]}" font-size="{v["size"]}" font-weight="{weight}" text-decoration="{decoration}" fill="{v["color"]}">{html.escape(v["text"])}</text>')
        return '\n'.join(out + ['</svg>'])

    def xml(self, parent, page_id):
        page = ET.SubElement(parent, 'diagram', id=page_id, name=self.name)
        model = ET.SubElement(page, 'mxGraphModel', grid='1', gridSize='10', guides='1',
                              tooltips='1', connect='1', arrows='0', fold='1', page='1',
                              pageScale='1', pageWidth=str(self.width), pageHeight=str(self.height),
                              math='0', shadow='0')
        cells = ET.SubElement(model, 'root')
        ET.SubElement(cells, 'mxCell', id='0')
        ET.SubElement(cells, 'mxCell', id='1', parent='0')
        for i, edge in enumerate(self.edges):
            points = edge['points']
            style = 'rounded=0;html=0;strokeWidth=1.5;'
            style += 'endArrow=open;endFill=0;strokeColor=#456d99;' if edge['arrow'] else f'endArrow=none;startArrow=none;strokeColor={INK};'
            for role, point, prefix in [('source', points[0], 'exit'), ('target', points[-1], 'entry')]:
                x, y, w, h = self.geometry[edge[role]]
                style += f'{prefix}X={(point[0]-x)/w};{prefix}Y={(point[1]-y)/h};{prefix}Perimeter=0;'
            cell = ET.SubElement(cells, 'mxCell', id=f'e{i}', parent='1', edge='1',
                                 source=edge['source'], target=edge['target'], style=style)
            geo = ET.SubElement(cell, 'mxGeometry', relative='1', attrib={'as': 'geometry'})
            if len(points) > 2:
                waypoints = ET.SubElement(geo, 'Array', attrib={'as': 'points'})
                for x, y in points[1:-1]:
                    ET.SubElement(waypoints, 'mxPoint', x=str(x), y=str(y))
        for v in self.vertices:
            shape = v['shape']
            style = ('text;strokeColor=none;fillColor=none;' if shape == 'text' else
                     f'shape={shape};rounded=0;strokeColor={INK};fillColor={v["fill"]};strokeWidth=1.5;')
            font_style = (1 if v['bold'] else 0) + (4 if v['underline'] else 0)
            style += f'html=0;align=center;verticalAlign=middle;fontFamily={v["font"]};fontSize={v["size"]};fontStyle={font_style};fontColor={v["color"]};whiteSpace=wrap;'
            cell = ET.SubElement(cells, 'mxCell', id=v['key'], value=v['text'], parent='1', vertex='1', style=style)
            ET.SubElement(cell, 'mxGeometry', x=str(v['x']), y=str(v['y']), width=str(v['w']), height=str(v['h']), attrib={'as': 'geometry'})


er = Diagram('ER model', 1800, 1460)
er.text('title', 'College Course Registration — ER Model', 300, 20, 1200, 50, 31, True)
entities = {
    'dept': ('DEPARTMENT', 730, 160), 'course': ('COURSE', 230, 460),
    'instructor': ('INSTRUCTOR', 780, 460), 'term': ('TERM', 1360, 460),
    'student': ('STUDENT', 230, 840), 'section': ('SECTION', 780, 840),
    'hold': ('STUDENT_HOLD', 230, 1200),
}
for key, (name, x, y) in entities.items():
    er.box(key, name, x, y, 240, 65, fill=BLUE, bold=True)
rels = {
    'has-course': ('HAS_COURSE', 335, 260, 220, 85),
    'employs': ('EMPLOYS', 790, 300, 220, 85),
    'offers': ('OFFERS', 460, 620, 220, 85),
    'teaches': ('TEACHES', 790, 620, 220, 85),
    'schedules': ('SCHEDULES', 1210, 620, 220, 85),
    'registers': ('REGISTERS', 510, 835, 180, 75),
    'waitlists': ('WAITLISTS', 510, 1025, 180, 75),
    'has-hold': ('HAS_HOLD', 240, 1030, 220, 85),
    'requires': ('REQUIRES', 25, 450, 160, 80),
}
for key, (name, x, y, w, h) in rels.items():
    er.box(key, name, x, y, w, h, 'rhombus', MINT, 21)

def link(source, target, points, label, x, y, width=105):
    er.edge(source, target, points)
    er.text('label-'+str(len(er.edges)), label, x, y, width, 32, 20)

link('dept', 'has-course', [(780,225),(445,260)], '(0,N)', 660,230)
link('course', 'has-course', [(450,460),(445,345)], '(1,1)', 455,420)
link('dept', 'employs', [(900,225),(900,300)], '(0,N)', 915,238)
link('instructor', 'employs', [(780,490),(740,490),(740,342.5),(790,342.5)], '(1,1)', 630,440)
link('course', 'offers', [(470,510),(570,620)], '(0,N)', 450,545)
link('section', 'offers', [(800,840),(570,705)], '(1,1)', 680,770)
link('instructor', 'teaches', [(900,525),(900,620)], '(0,N)', 915,550)
link('section', 'teaches', [(900,840),(900,705)], '(1,1)', 915,770)
link('term', 'schedules', [(1480,525),(1320,620)], '(0,N)', 1410,550)
link('section', 'schedules', [(1020,840),(1320,705)], '(1,1)', 1110,770)
link('student', 'registers', [(470,872.5),(510,872.5)], '(0,N)', 445,802)
link('section', 'registers', [(780,872.5),(690,872.5)], '(0,N)', 680,802)
link('student', 'waitlists', [(440,905),(490,950),(490,1062.5),(510,1062.5)], '(0,N)', 415,943)
link('section', 'waitlists', [(980,905),(1100,970),(1100,1062.5),(690,1062.5)], '(0,N)', 1110,938)
link('student', 'has-hold', [(350,905),(350,1030)], '(0,N)', 235,952)
link('hold', 'has-hold', [(350,1200),(350,1115)], '(1,1)', 235,1150)
link('course', 'requires', [(230,490),(185,490)], 'dependent (0,N)', 25,405,235)
link('course', 'requires', [(300,525),(300,590),(105,590),(105,530)], 'required (0,N)', 30,596,210)

# Entity keys and relationship attributes use the earlier submission's oval style.
attrs = [
    ('dept','department_id',760,90,180,[(850,160),(850,140)],True),
    ('course','course_id',260,370,180,[(350,460),(350,420)],True),
    ('instructor','instructor_id',1040,410,180,[(1020,490),(1040,435)],True),
    ('term','term_id',1390,370,180,[(1480,460),(1480,420)],True),
    ('student','student_id',260,750,180,[(350,840),(350,800)],True),
    ('section','section_id',1180,835,180,[(1020,872.5),(1180,860)],True),
    ('hold','hold_id',260,1295,180,[(350,1265),(350,1295)],True),
    ('registers','registered_at',530,930,190,[(600,910),(625,930)],False),
    ('registers','status',740,945,125,[(650,890),(802.5,945)],False),
    ('registers','final_grade',750,1000,180,[(650,890),(950,930),(950,1025),(930,1025)],False),
    ('waitlists','joined_at',740,1130,180,[(600,1100),(830,1130)],False),
]
for i, (owner, name, x, y, width, pts, key) in enumerate(attrs):
    attr = 'a'+str(i)
    er.box(attr,name,x,y,width,50,'ellipse',size=20,underline=key)
    er.edge(owner,attr,pts)
er.text('legend1','(1,1) = exactly one; (0,N) = zero or many. Labels beside an entity show its participation.',80,1360,1640,35,21)
er.text('legend2','REGISTERS → registrations; WAITLISTS → waitlist_entries; REQUIRES → course_prerequisites.',80,1398,1640,35,21)

# Read every field, key and foreign-key endpoint from the executable SQL.
sql = (ROOT/'sql/schema.sql').read_text()
tables = {}
for name, body in re.findall(r'CREATE TABLE (\w+)\s*\((.*?)\) ENGINE=',sql,re.S):
    fields = [(m.group(1), ' NOT NULL' not in m.group(2)) for m in re.finditer(r'^  ([a-z]\w*)\s+([^\n]+)',body,re.M)]
    pk = re.search(r'PRIMARY KEY \(([^)]+)\)',body).group(1).replace(' ','').split(',')
    foreign = re.findall(r'FOREIGN KEY \((\w+)\)\s*REFERENCES (\w+) \((\w+)\)',body,re.S)
    unique = re.findall(r'UNIQUE \(([^)]+)\)',body)
    tables[name] = dict(fields=fields,pk=pk,foreign=foreign,unique=unique)
assert len(tables)==10 and sum(len(t['foreign']) for t in tables.values())==12
order=['departments','students','instructors','courses','terms','sections','registrations','course_prerequisites','waitlist_entries','student_holds']
schema = Diagram('Relational schema',2000,1480)
schema.text('title','College Course Registration — Relational Schema',350,15,1500,55,31,True)
field_boxes, row_y = {}, {}
for i, name in enumerate(order):
    y=125+i*126;row_y[name]=y
    schema.text('name-'+name,name,480,y-42,340,35,26,True)
    x=480
    foreign_fields={fk[0] for fk in tables[name]['foreign']}
    for field, nullable in tables[name]['fields']:
        label=field+('?' if nullable else '')
        width=max(150,len(label)*15+32)
        key=name+'.'+field
        schema.box(key,label,x,y,width,52,fill='#f1f6fc',size=24,
                   underline=field in tables[name]['pk'],
                   color='#215da2' if field in foreign_fields else INK,font='Courier New')
        field_boxes[(name,field)]=(key,x+width/2,y+52)
        x+=width
    if tables[name]['unique']:
        caption='UQ: '+'; '.join(tables[name]['unique'])
        schema.text('unique-'+name,caption,900,y-40,1000,33,18)
    assert x < schema.width-20, (name,x)
target_counts={}
for name in order:
    for j,(field,parent,parent_field) in enumerate(tables[name]['foreign']):
        source,sx,sy=field_boxes[(name,field)]
        target,tx,ty=field_boxes[(parent,parent_field)]
        lane=65+len(schema.edges)*29
        target_count=target_counts.get(parent,0);target_counts[parent]=target_count+1
        schema.edge(source,target,[(sx,sy),(sx,sy+14+j*9),(lane,sy+14+j*9),
                                  (lane,ty+18+target_count*9),(tx,ty+18+target_count*9),(tx,ty)],True)
schema.text('legend','Underlined = primary key; blue = foreign key; ? = nullable; UQ = unique key.',350,1400,1500,40,23)
schema.text('legend2','Arrows point from each foreign-key field to its referenced primary-key field.',350,1440,1500,32,21)

mxfile=ET.Element('mxfile',host='app.diagrams.net',type='device')
er.xml(mxfile,'er-model');schema.xml(mxfile,'relational-schema')
ET.indent(mxfile,space='  ')
(DOCS/'registration-design.drawio').write_text(ET.tostring(mxfile,encoding='unicode'))
(DOCS/'er-diagram.svg').write_text(er.svg())
(DOCS/'schema-diagram.svg').write_text(schema.svg())
print('Updated draw.io source, ER SVG, and relational schema SVG (10 tables, 12 foreign keys).')
