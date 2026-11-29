"""Print the C100 SVG at 1 SVG user unit = 1 mm on A4."""
from pathlib import Path
import xml.etree.ElementTree as ET
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'hardware/layout/fc_sfc_c100.svg'
view=list(map(float,ET.parse(source).getroot().attrib['viewBox'].split()))
drawing=svg2rlg(str(source))
scale=view[2]*mm/drawing.width
assert abs(drawing.height*scale-view[3]*mm)<.01
drawing.scale(scale,scale);drawing.width=view[2]*mm;drawing.height=view[3]*mm
out=ROOT/'output/pdf/fc_sfc_c100_A4_100percent.pdf'
c=canvas.Canvas(str(out),pagesize=A4,pageCompression=1)
c.setTitle('FC SFC C100 placement - A4 actual size 100 percent')
c.setViewerPreference('PrintScaling','None')
c.setFont('Helvetica-Bold',13);c.drawString(20*mm,277*mm,'FC / SFC C100 - ACTUAL SIZE (1:1)')
c.setFont('Helvetica',9)
c.drawString(20*mm,269*mm,'A4 portrait / Print at 100% or Actual size. Disable Fit / Shrink.')
c.drawString(20*mm,263*mm,'TOP VIEW - not mirrored. Board outline: 100 x 100 mm.')
renderPDF.draw(drawing,c,(A4[0]-drawing.width)/2,120*mm)
c.setFont('Helvetica',9)
c.drawString(20*mm,107*mm,'Check the 50 mm scale below with a ruler before using as a template.')
c.drawString(20*mm,101*mm,'Placement review only - unrouted PCB, not manufacturing artwork.')
c.setLineWidth(.25)
c.line(30*mm,85*mm,80*mm,85*mm)
for i in range(11):
 x=(30+5*i)*mm;c.line(x,85*mm,x,(88 if i%2==0 else 86.5)*mm)
c.drawCentredString(55*mm,80*mm,'50 mm')
c.drawString(20*mm,64*mm,'Source: hardware/layout/fc_sfc_c100.svg')
c.showPage();c.save();print(out)
