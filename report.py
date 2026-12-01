from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

def pdf_report(site,names,rows,notes):
    b=BytesIO(); styles=getSampleStyleSheet(); story=[]
    def p(t,style='BodyText'):
        story.append(Paragraph(escape(str(t)).replace('\n','<br/>'),styles[style])); story.append(Spacer(1,7))
    p('MEET – Geothermal Surface Engineering Lab','Title'); p('TD M1 non noté – rendu obligatoire'); p('Participants : '+names); p('Cas de travail : '+site)
    p('Scénarios enregistrés','Heading2')
    for row in rows:
        p(row['label'],'Heading3')
        data=[['Paramètre / résultat','Valeur']]+[[str(k),str(round(v,3) if isinstance(v,float) else v)] for k,v in row.items() if k!='label']
        table=Table(data,colWidths=[270,215],repeatRows=1); table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#163D46')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#EDF3F3')]),('FONTSIZE',(0,0),(-1,-1),9),('VALIGN',(0,0),(-1,-1),'TOP')]))
        story.append(table); story.append(Spacer(1,12))
    for k,v in notes.items(): p(k,'Heading2'); p(v or 'À compléter')
    p('Les entrées sont des hypothèses pédagogiques. Le modèle ORC est une approximation exergétique, sans propriétés du fluide organique ni dimensionnement constructeur.')
    SimpleDocTemplate(b,pagesize=A4,rightMargin=55,leftMargin=55).build(story)
    return b.getvalue()
