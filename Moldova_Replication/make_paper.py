from pathlib import Path
import os,subprocess
import pandas as pd,numpy as np
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
P=Path(__file__).resolve().parent; R=P.parent
B=P/'replication' if (P/'replication'/'Identification_V2').exists() else R
F=P/'figures'; E=P/'exhibits'
out=R/'Moldova_Working_Paper_V7.docx'
d=Document();s=d.sections[0];s.page_width=Inches(8.5);s.page_height=Inches(11)
s.left_margin=s.right_margin=s.top_margin=s.bottom_margin=Inches(1)
s.header_distance=s.footer_distance=Inches(.5)
for n in ['Normal','Title','Subtitle','Heading 1','Heading 2','Caption','Footer','Header','Footnote Text']:
 if n not in d.styles:continue
 st=d.styles[n];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0);st.font.size=Pt(12)
 for r in st.element.xpath('./w:rPr/w:rFonts'):
  for k in list(r.attrib):
   if 'theme' in k.lower():del r.attrib[k]
  for a in ['ascii','hAnsi','eastAsia','cs']:r.set(qn('w:'+a),'Times New Roman')
 st.paragraph_format.space_after=Pt(6);st.paragraph_format.line_spacing=1.1
for n,z in [('Title',19),('Subtitle',12),('Heading 1',15),('Heading 2',12),('Caption',10),('Footer',10),('Header',9)]:d.styles[n].font.size=Pt(z)
d.styles['Caption'].font.italic=False
d.styles['Caption'].paragraph_format.space_after=Pt(4)
for n in ['Title','Heading 1','Heading 2']:
 d.styles[n].paragraph_format.keep_with_next=True;d.styles[n].paragraph_format.space_before=Pt(9)
for b in d.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):b.set(qn('w:val'),'nil')
footer=s.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
notes=[]
pending=False
def flag(z):
 global pending
 if pending:z.paragraph_format.page_break_before=True;pending=False
 return z
def p(t='',style=None):return flag(d.add_paragraph(t,style))
def h(t):return flag(d.add_heading(t,1))
def h2(t):return flag(d.add_heading(t,2))
def page():
 global pending
 pending=True
def cite(t,src,url,link):
 z=p(t);m=f'[[FN{len(notes)+1}]]';z.add_run(m);notes.append((m,src,url,link));return z
def eq(t):
 z=p(t);z.alignment=WD_ALIGN_PARAGRAPH.CENTER;z.paragraph_format.keep_with_next=True
 z.runs[0].italic=True
def table(title,headers,rows,widths,desc=None):
 c=p(title,'Caption');c.runs[0].bold=True;c.paragraph_format.keep_with_next=True
 t=d.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for a,w in zip(t.columns,widths):a.width=Inches(w)
 for i,row in enumerate([headers]+rows):
  cells=t.rows[0].cells if i==0 else t.add_row().cells
  for j,(cell,v) in enumerate(zip(cells,row)):
   cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   z=cell.paragraphs[0];z.paragraph_format.line_spacing=1.0;z.paragraph_format.space_after=Pt(2.5);z.paragraph_format.space_before=Pt(2.5)
   r=z.add_run(str(v));r.font.name='Times New Roman';r.font.size=Pt(10.5);r.bold=i==0
   if j>0:z.alignment=WD_ALIGN_PARAGRAPH.RIGHT
   tc=cell._tc.get_or_add_tcPr();sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E8EDF2' if i==0 else ('F6F6F6' if i%2==0 else 'FFFFFF'));tc.append(sh)
  pr=t.rows[i]._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if i==0:
   pr.append(OxmlElement('w:tblHeader'))
   for cell in cells:cell.paragraphs[0].paragraph_format.keep_with_next=True
 if desc:p(desc,'Caption')
def fig(name,title,desc,width=5.35):
 c=p(title,'Caption');c.runs[0].bold=True;c.paragraph_format.keep_with_next=True
 z=p();z.alignment=WD_ALIGN_PARAGRAPH.CENTER;z.paragraph_format.keep_with_next=True;z.add_run().add_picture(str(F/name),width=Inches(width))
 p(desc,'Caption')
def ref(t):
 z=p(t);z.paragraph_format.left_indent=Inches(.25);z.paragraph_format.first_line_indent=Inches(-.25);z.paragraph_format.space_after=Pt(4)
O=P/'outputs'; I=P/'inputs'
r=pd.read_csv(O/'route_seasons.csv',dtype={'hs4':str});c=pd.read_csv(O/'concentration.csv',dtype={'hs4':str})
def pc(x):return f'{100*x:.1f}'
def get(hs,y,rt,win='Aug-Jun'):return r[(r.hs4==hs)&(r.year==y)&(r.route==rt)&(r.window==win)].iloc[0]
def conc(hs,y,win='Aug-Jun',basis='tonnes'):return c[(c.hs4==hs)&(c.year==y)&(c.window==win)&(c.basis==basis)].iloc[0]
def year(y):return f'{y}/{str(y+1)[2:]}'
WB='https://documents1.worldbank.org/curated/en/396621500264036807/pdf/117436-WP-P124627-PUBLIC-RapidAssessmentoftheHorticultureIndurstryinMoldova.pdf'
FARM='https://madrm.gov.md/sites/default/files/Documente%20atasate%20Advance%20Pagines/Studiu%20Sector%20Pomicol%20RM%20-%20%20APM_FARM%20final.pdf'
US='https://apps.fas.usda.gov/newgainapi/api/report/downloadreportbyfilename?filename=Fresh+Deciduous+Fruit+Annual_Moscow+ATO_Russian+Federation_11-22-2016.pdf'
z=p('Diversification or Displacement?','Title');z.alignment=WD_ALIGN_PARAGRAPH.CENTER
z=p('Differential fruit-export adjustment after Moldova’s 2014 Russian trade restrictions','Subtitle');z.alignment=WD_ALIGN_PARAGRAPH.CENTER
for line in ['Jason Brownlow','University of California, Davis','December 29, 2026','Working paper']:
 z=p(line);z.alignment=WD_ALIGN_PARAGRAPH.CENTER;z.paragraph_format.space_after=Pt(2)
h('Abstract')
p('How did Moldovan fruit exports adjust after Russia’s July 2014 restrictions? For apples, pears and quinces (HS 0808), country HHI fell from 0.850 in 2013/14 to 0.452 in 2015/16, yet the share reaching Russia, Belarus and Kazakhstan went from 97.8% to 90.8% and back to 99.2%; direct Russian sales accounted for 34.4% in 2015/16. Stone fruit instead expanded its outside-region sales. By August–December 2016, direct Russia absorbed 98.8% of HS 0808 exports, while stone fruit retained substantial European outlets. HS 0808 world unit value fell 26.6%; the Belarus-bound unit value fell 69.7% in a baseline-weighted comparison of matched months. Finer-product evidence is consistent with differences in alternative market access. These results distinguish recorded country diversification from durable market adjustment.')
p('Keywords: trade adjustment; export diversification; fruit; economic coercion; Moldova. JEL: F14, F15, F51.')
h('1. Introduction')
p('The apparent diversification of Moldova’s apple, pear and quince exports after the 2014 Russian restrictions presents a paradox: by 2015/16, destination concentration was nearly half its 2013/14 level, yet a larger share of exports reached Russia, Belarus and Kazakhstan. Stone fruit followed a different path, retaining substantial outside-region sales. By late 2016, direct Russian sales again overwhelmingly dominated HS 0808. The contrast shows why a lower country concentration index alone is insufficient evidence of durable diversification.')
p('I ask how the two fruit headings adjusted and whether alternative destinations persisted as Russian access improved. The contribution is to quantify the difference between geographical redistribution and sustained access to alternative markets using matched seasons, absolute quantities and recorded unit values. I then assess the scale of the Belarus corridor against Russian import records and examine narrower apple and plum evidence.')
page()
h('2. Institutional setting and related literature')
cite('Russia suspended Moldovan fresh-fruit imports in July 2014, affecting apples, plums, apricots and peaches among other products. The August restrictions on other suppliers to Russia and September duty changes complicate a comparison across countries and products. Moldova’s Deep and Comprehensive Free Trade Area (DCFTA) with the EU began provisional application on September 1, 2014. The EU introduced preferential access for fresh apples and plums, including annual quotas of 40,000 and 10,000 tonnes respectively under the DCFTA; later autonomous preferences provided additional concessions. These were coincident policy changes, not isolated treatment arms.','IMF, Republic of Moldova, Country Report 14/346 (2014), annex I; Regulation (EU) 1383/2014, recitals 3–5 and annex; Moldova Ministry of Economy, Informative Notes on DCFTA Tariff Quotas (2014).','https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32014R1383','Regulation (EU) 1383/2014')
cite('In February 2015, Russia permitted ten Moldovan firms to restart apple exports on a trial basis. The policy regime therefore varied over time and across firms. I distinguish the initial disruption from later adjustment rather than assuming a permanent ban. Observed direct shipments can establish the recovery of trade but not unrestricted access for every producer.','Moldpres, “Moldovan Agriculture Minister Gives Details on Resumption of Apple Exports to Russia,” February 26, 2015.','https://www.moldpres.md/eng/economy/moldovan-agriculture-minister-gives-details-on-resumption-of-apple-exports-to-russia-','Moldovan Agriculture Minister Gives Details on Resumption of Apple Exports to Russia')
cite('Całus (2014), reporting producer accounts, described Belarusian intermediaries obtaining Belarusian origin documentation for Moldovan fruit and cited EUBAM evidence of sharp increases in shipments to Belarus. Thus the possibility of rerouting was documented contemporaneously. My contribution is not to discover that practice, but to measure the persistence, scale and recorded unit values of the adjustment through 2016, and contrast it with stone fruit’s external-market growth.','Kamil Całus, “Russian Sanctions against Moldova. Minor Effects, Major Potential,” OSW Commentary no. 152, November 6, 2014, p. 3.','https://www.osw.waw.pl/en/publikacje/osw-commentary/2014-11-06/russian-sanctions-against-moldova-minor-effects-major','Russian Sanctions against Moldova')
cite('Caselli et al. show how international diversification may reduce aggregate volatility when country-specific shocks matter, despite specialization. Their analysis motivates distinguishing distinct markets from countries exposed to common shocks. The WTO similarly treats diversified trading relationships as a potential source of resilience. My measures concern recorded destination dependence, rather than the variance of national output or income.','Francesco Caselli et al., “Diversification Through Trade,” Quarterly Journal of Economics 135, no. 1 (2020): 449–502; WTO, World Trade Report 2021.','https://doi.org/10.1093/qje/qjz028','Diversification Through Trade')
page()
cite('Crozet and Hinz find that the 2014 Russian sanctions dispute affected trade beyond the directly restricted products; this cautions against assuming that nominally unrestricted goods are valid controls. Corsetti, Demir and Javorcik use Turkish firm-level records after the 2022 sanctions to study the interaction of export opportunities, transaction risks and pricing. Their data permit mechanism tests that aggregate customs records cannot replicate.','Matthieu Crozet and Julian Hinz, “Friendly Fire,” Economic Policy 35, no. 101 (2020): 97–146; Giancarlo Corsetti, Banu Demir and Beata Javorcik, “Trading around Geopolitics,” CEPR DP 20625 (2025).','https://doi.org/10.1093/epolic/eiaa006','Friendly Fire')
cite('Fisman and Wei use matched product-level reporting discrepancies between trading partners to investigate tariff evasion. That approach clarifies a limit of this study: a Moldovan shipment to Belarus and a Belarus-attributed Russian import are not a conventional bilateral mirror pair. They cannot identify a common physical shipment. A World Bank assessment documents examples of repackaging and onward trade and also highlights barriers to EU market access. I use the available cross-border quantities to delimit a possible mechanism, not to impute sanctions circumvention.','Raymond Fisman and Shang-Jin Wei, “Tax Rates and Tax Evasion,” Journal of Political Economy 112, no. 2 (2004): 471–496; World Bank, Rapid Assessment of the Horticulture Industry in Moldova (2015), paras. 54–60, 72–74.','https://doi.org/10.1086/381476','Tax Rates and Tax Evasion')
h('3. Data and sample construction')
cite('The main data are National Bureau of Statistics (NBS) monthly domestic-origin exports by recorded country and HS four-digit heading, January 2010–December 2016. The assembled monthly extraction ends in December 2016; this permits comparison of two complete post-restriction seasons and a final matched August–December window after reopening, but not longer-run persistence. The original extraction contains 60,900 heading-country-month records over 21 headings. The focal sample contains 4,704 records: 36 destinations for HS 0808 and 20 for HS 0809 over 84 months. Quantities are kilograms; values are nominal US dollars in thousands. A fresh reconstruction of the Romanian-language extraction reconciles every record of the full panel with the archived long-form data. Dashes in recorded cells are treated as zero; absent foreign-reporter entries are not.','National Bureau of Statistics of Moldova, Statbank, monthly domestic-origin exports by product and destination (2010–2016).','https://statbank.statistica.md/','Statbank')
p('Three auxiliary sources have different scopes: USDA Foreign Agricultural Service (FAS) Russian apple, pear and grape import matrices (marketing years); a 2015 World Bank customs table for apples and plums by broad destination (calendar years); and a 2018 AGROinform study reproducing selected NBS bilateral apple and plum series. The latter two offer finer products than the main extraction, but not a complete harmonized monthly HS6 panel. They are not merged into the NBS sample or treated as independent national statistics.')
page()
h('4. Empirical strategy')
h2('4.1 Matched seasonal accounting')
p('Let y denote a season starting in August. I compare August 2013–June 2014 with the corresponding eleven months of 2014/15 and 2015/16; July is omitted because the restriction began mid-month. For the acute disruption I compare August–January windows, ending before the February reopening. To test later persistence I compare August–December in all years through 2016, with no extrapolation into 2017. Calendar- and July–June-year results appear in the replication archive; the latter aligns with the Russian apple/pear marketing years.')
p('Exports are assigned to five mutually exclusive buckets: Russia (R), Belarus (B), Kazakhstan (K), the EU-28 as constituted in 2014 (E), and all remaining destinations (O). The regional group G is Russia, Belarus and Kazakhstan, the 2014 customs-union members. Let X be export value or physical weight. Total change and regional share are:')
eq('ΔX = ΔX_R + ΔX_B + ΔX_K + ΔX_E + ΔX_O;   S = (X_R + X_B + X_K)/X.')
p('The regional measure includes direct Russian trade; I report its components. Both headings use the same destination and timing definitions.')
h2('4.2 Separate concentration from exposure')
p('For country i, let s_i denote its share of total exports. Conditional within-region and outside-region concentration summarize the distribution of trade among destinations given that exports reach that group:')
eq('H_C = Σ s_i² = S² H_in + (1 − S)² H_out.                         (1)')
p('Here H_in = Σ_{i∈G}(s_i/S)², and H_out = Σ_{i∉G}(s_i/(1−S))². I report conditional concentration and the inverse country HHI, 1/H_C, separately from S. The conditional indices are undefined if the corresponding group has no exports. The regional share describes recorded exposure to the customs-union members, not an estimate of common demand risk.')

page()
h2('4.3 Values, mechanisms and temporal comparison')
p('For destination group d, product p and season t, unit value U equals total nominal dollars divided by total kilograms in that cell. Aggregating first weights shipment-level unit values by weight. I calculate bilateral as well as grouped U and report volume alongside it. I compare monthly U in identical calendar months and destination groups, requiring at least one tonne and positive value in both periods; the baseline quantity-weighted log change is exp(Σ w_m log(U_post,m/U_pre,m)) − 1, where weights sum to one over common-support months. I also report the median monthly log change, transformed back into percentage terms. This is a seasonality and composition check, not a quality-adjusted price index.')
p('To distinguish changes in the route unit values from changes in where exports are sold, define aggregate U = Σ_d s_d u_d, where s_d is a route’s weight share. The exact symmetric shift-share identity is:')
eq('ΔU = Σ_d [(s_d,0 + s_d,1)/2] Δu_d + Σ_d [(u_d,0 + u_d,1)/2] Δs_d.       (2)')
p('The first term holds route weights at their average; the second holds route unit values at their average. All five route groups have positive quantities in the matched seasons. I also compute the two polar orderings, updating unit values first or shares first, because the allocation of their interaction is not unique. Each term is divided by initial aggregate U to report percentage-point contributions; the sum equals the percentage change in U.')
p('For the product contrast let D_t = (1−S_0809,t) − (1−S_0808,t). I compare changes in D following the restrictions with adjacent matched pre-restriction seasons. Both headings were exposed, so this is a historical comparison rather than a difference-in-differences design.')
p('I also compare pre-restriction shipment concentration over calendar months to assess whether shorter marketing periods plausibly constrain storage or redirection. This is a proxy for observed shipment timing and not a measure of physical perishability.')
h2('4.4 External diagnostics')
p('Russian import matrices provide a scale and timing comparison with Belarus-bound Moldovan exports, including the pre-restriction period.')
page()
h('5. Results')
h2('5.1 The concentration paradox and initial trade adjustment')
fig('route_shares.png','Figure 1. Recorded destination shares by product and season','Source: NBS; August–June, every July excluded. The dotted line separates pre- and post-restriction seasons. Upper panels are weighted by kilograms; lower panels magnify the EU and other shares on a common scale.',6.3)
rows=[]
for hs in ['0808','0809']:
 for y in [2013,2014,2015]:
  a=[get(hs,y,k) for k in ['Russia','Belarus','Kazakhstan','EU28','Other']]
  rows.append([hs,year(y)]+[f'{v.tonnes/1000:.2f}' for v in a]+[f'{get(hs,y,"World").tonnes/1000:.2f}',pc(conc(hs,y).S)])
table('Table 1. Physical exports by route (thousand tonnes)', ['HS','Season','Russia','Belarus','Kazak.','EU','Other','Total','S (%)'],rows,[.48,.72,.81,.74,.72,.69,.69,.79,.86],'Source: NBS; August–June. S = share of world export quantity to Russia, Belarus and Kazakhstan. Totals may differ from rounded components.')
p('The concentration paradox reflects a sharp initial relocation of shipments. From August 2013–January 2014 to August 2014–January 2015, HS 0808 direct Russian shipments fell by 139.5 thousand tonnes, with additional Belarus and Kazakhstan sales offsetting 54.2% and additional outside-region sales 5.0%. For HS 0809, the respective offsets were 58.5% and 17.1%. ')
p('By 2015/16, direct Russian HS 0808 sales recovered from 13.3 to 36.1 thousand tonnes, as Belarus and Kazakhstan sales declined. Stone fruit also recovered some direct Russian exports, but its EU tonnage continued to grow. Regional persistence thus includes reopening and cannot be read as evidence of an enduring detour.')
page()
h2('5.2 Durable outside-region sales, not just a lower HHI')
rows=[]
for hs in ['0808','0809']:
 for y in [2013,2014,2015]:
  z=conc(hs,y);rows.append([hs,year(y),pc(z.S),f'{z.country_HHI:.3f}',f'{z.within_HHI:.3f}',f'{z.outside_HHI:.3f}',f'{z.effective_country:.2f}'])
table('Table 2. Physical-weight concentration and regional share',['HS','Season','S (%)','Country HHI','Within HHI','Outside HHI','1/HHI country'],rows,[.65,.9,.8,1.05,1.05,1.05,1.0],'Source: NBS; August–June. Conditional HHIs use within- or outside-region weights.')
p('HS 0808’s outside-region HHI fell sharply in 2015/16, from 0.726 before restrictions to 0.143, but this applied to less than 1% of exported weight. The effective number of recorded outside-region destinations increased to seven, conditional on that very small pool. Thus outside-market diversity by itself does not imply economically meaningful diversification. Its regional share rose by 1.47 percentage points using unrounded values (97.75% to 99.22%), while country HHI nearly halved.')
p('For HS 0809, regional concentration initially rose as Belarus became dominant, even while outside-region sales expanded. By 2015/16 within-region and outside-region HHI had both declined relative to 2013/14, and outside-region physical sales increased from 0.70 to 7.12 thousand tonnes. EU-bound quantity rose from 0.40 to 6.03 thousand tonnes, while HS 0808 EU quantity fell from 3.30 to 0.27 thousand tonnes. In value terms the corresponding regional shares were 97.7% to 69.7% for stone fruit and 98.5% to 97.8% for HS 0808.')
p('The difference in outside-region shares (HS 0809 minus HS 0808) was −0.1 percentage points in 2013/14, compared with −3.3, −1.3 and −1.2 points in the three earlier seasons. It expanded to 8.9 and 24.7 points in 2014/15 and 2015/16. The largest adjacent pre-restriction change was 2.0 points.')
page()
h2('5.3 A longer window reveals reconcentration')
fig('late_reopening.png','Figure 2. Matched late-season physical exports, through 2016','Source: NBS; August–December for each calendar year. Upper panels show all routes; lower panels isolate EU and other tonnage. Both products share the same vertical scale within each row.',6.3)
rows=[]
for hs in ['0808','0809']:
 for y in [2013,2014,2015,2016]:
  z=conc(hs,y,'Aug-Dec');a=get(hs,y,'Russia','Aug-Dec');b=get(hs,y,'Belarus','Aug-Dec');e=get(hs,y,'EU28','Aug-Dec'); rows.append([hs,str(y),pc(a.quantity_share),pc(b.quantity_share),pc(z.S),f'{e.tonnes/1000:.2f}',f'{z.country_HHI:.3f}'])
table('Table 3. Late-season destination adjustment (August–December)',['HS','Year','Russia (%)','Belarus (%)','Region (%)','EU (000 t)','Country HHI'],rows,[.6,.6,1.0,1.05,1.05,1.0,1.2],'Source: NBS. Region includes Russia, Belarus and Kazakhstan; shares by weight.')
p('The full observed horizon strengthens the reopening interpretation. By August–December 2016 HS 0808 shipped 71.9 thousand tonnes directly to Russia, 98.8% of its total, and its country HHI rose to 0.976, above the 2013 late-season level of 0.848. The apparent country diversification did not persist. Stone fruit also reconcentrated within the region, but EU volume was 7.10 thousand tonnes versus 0.40 thousand before the restrictions, and its outside-region share remained 26.6% versus 2.4%.')
p('These five-month results avoid projecting an incomplete 2016/17 harvest year. They also prevent the earlier 2015/16 endpoint from being mistaken for permanent market restructuring.')
page()
h2('5.4 Replacement routes and unit values')
fig('unit_values.png','Figure 3. Nominal export unit values by route and product','Source: NBS; August–June. Lines use pooled value divided by pooled net weight. Values for very small flows can be composition-sensitive; zero-quantity cells are omitted.',6.3)
rows=[]
for hs in ['0808','0809']:
 for k in ['Russia','Belarus','Kazakhstan','EU28','World']:
  q=[get(hs,y,k) for y in [2013,2014,2015]]
  rows.append([hs,k]+[f'{a.usd_per_kg:.3f}' for a in q]+[f'{100*(q[-1].usd_per_kg/q[0].usd_per_kg-1):+.1f}%'])
table('Table 4. Pooled unit values (nominal USD/kg)',['HS','Route','2013/14','2014/15','2015/16','Change to 15/16'],rows,[.60,1.30,1.05,1.05,1.05,1.45],'Source: NBS; August–June. Change relative to 2013/14. The unit value is not a quality-adjusted price.')
p('HS 0808’s Belarus-bound unit value fell by 72.3% over two seasons as volumes increased almost tenfold, while the direct-Russia unit value rose by 20.1%. For stone fruit the Belarus unit value fell 54.1%, but expansion to the EU occurred with a lower unit value initially ($0.202), then recovery to $0.338/kg. The 2015/16 HS 0808 EU unit value was higher than before, yet the volume was very small. Higher observed unit value did not imply scalable market access.')
page()
h2('5.5 Is the Belarus unit-value decline an outlier?')
p('The low 2015/16 Belarus value warrants particular scrutiny. Table 5 displays all eight positive-volume months. Each has a lower unit value than the corresponding 2013/14 month; the baseline-quantity-weighted geometric decline is 69.7% (median decline 73.2%). In 2014/15 the corresponding decline was 56.6% across nine matched months. Thus the result is not simply a shift in shipment timing.')
ma=pd.read_csv(O/'belarus_monthly_audit.csv')
rows=[[a.month,f'{a.quantity/1e6:.2f}',f'{a.usd/1e6:.2f}',f'{a.baseline_uv:.3f}',f'{a.unit_value:.3f}',f'{a.volume_share*100:.1f}'] for _,a in ma.query("season==2015 and quantity>0").iterrows()]
table('Table 5. HS 0808 Belarus-bound monthly values, 2015/16',['Month','Volume (000 t)','Value ($m)','2013/14 USD/kg','2015/16 USD/kg','Weight (%)'],rows,[.9,1.15,1.05,1.2,1.2,1.0],'Source: NBS raw extraction and author calculations. Baseline unit values refer to the matching calendar month in 2013/14. Weight is share of the 2015/16 Belarus tonnage. April–June had zero recorded quantity and value.')
p('January and February 2016 account for 33.7% of seasonal weight and both have unit values near $0.082/kg; November–February account for 71.9%. Omitting either month or any other single positive month leaves pooled unit values between $0.096 and $0.104/kg. Omitting both January and February raises the pooled value only to $0.109/kg, far below the baseline $0.359/kg. All 66 quantity and value cells over the three matched seasons reconcile to the original NBS extract, with no positive-quantity/zero-value or reverse discrepancies.')
p('The decline survives omission of any one month and comparison of like calendar months; individual shipments are not available. Systematic valuation or reporting problems, product grades and changes in apple/pear composition remain possible.')
h2('5.6 Secondary accounting: aggregate unit values')
p('The HS 0808 world unit value fell 26.6%, from $0.247 to $0.181/kg. The symmetric decomposition allocates −19.9 percentage points to within-route value changes and −6.7 points to route mix. Updating unit values first gives +15.8 and −42.4 points; reversing the order gives −55.6 and +29.0. Neither component has a robust sign. Only their sum is invariant; the large interaction makes separate attribution convention-dependent. Full results for both products are in the replication archive. The matched-month Belarus comparison is the stronger evidence of lower recorded unit values.')
page()
h2('5.7 What might explain product heterogeneity?')
cite('The contemporaneous World Bank horticulture assessment provides an explicit apple/plum comparison. Its customs table for calendar 2013 and 2014 indicates that apple access to European buyers remained limited even as plums expanded. The report also notes requirements for export quality, traceability, grading and packaging. This makes market-access capacity a plausible explanation, but differences in exporter characteristics and harvest conditions remain possible.','World Bank, Rapid Assessment of the Horticulture Industry in Moldova (March 2015), table 3, paras. 54–60.','https://documents1.worldbank.org/curated/en/396621500264036807/pdf/117436-WP-P124627-PUBLIC-RapidAssessmentoftheHorticultureIndurstryinMoldova.pdf#page=28','Rapid Assessment of the Horticulture Industry in Moldova')
ex=pd.read_csv(O/'external_apple_plum.csv')
rows=[[a['product'].title(),str(a.year),f'{a.world_tonnes:,}',f'{a.eu_tonnes:,}',pc(a.eu_share),f'{a.eu_usd_per_kg:.3f}'] for _,a in ex.iterrows()]
table('Table 6. Finer-product evidence: EU exports in calendar years',['Product','Year','World (t)','EU (t)','EU share (%)','EU USD/kg'],rows,[1.1,.7,1.25,1.0,1.25,1.2],'Source: World Bank (2015), table 3, Moldovan Customs Department. All figures are from that table; not joined to the domestic-origin seasonal panel.')
p('The World Bank comparison covers two products in two calendar years: apple EU quantity approximately halved, whereas plum EU quantity rose more than tenfold. This is consistent with product-specific differences in alternative market access. Since both apples and plums received preferential access, the existence of a quota alone cannot explain their different performance. Quota sizes, utilization, standards compliance and product characteristics are competing explanations.')
page()
cite('A subsequent AGROinform sector study reproduces selected annual bilateral series for apples and plums. During 2014–2016 apple tonnage to Romania fell from 1,524 to 39 tonnes; plum tonnage rose from 3,572 to 4,947 tonnes. Both products regained direct Russian sales. Table 7 reproduces the relevant observations rather than extending their coverage to missing partners.','Federația Agricultorilor din Moldova AGROinform, Analiza internă și externă a sectorului producerii de fructe al Republicii Moldova (June 2018), figs. 18 and 20, pp. 52–53.','https://madrm.gov.md/sites/default/files/Documente%20atasate%20Advance%20Pagines/Studiu%20Sector%20Pomicol%20RM%20-%20%20APM_FARM%20final.pdf#page=52','Analiza internă și externă a sectorului producerii de fructe al Republicii Moldova')
ext=pd.read_csv(O/'external_selected_routes.csv')
rows=[[a['product'].title(),a.route]+[f'{a[k]:,}' for k in ['2014','2015','2016']] for _,a in ext.iterrows()]
table('Table 7. Selected apple and plum destinations, calendar-year tonnes',['Product','Destination','2014','2015','2016'],rows,[1.1,1.8,1.2,1.2,1.2],'Source: AGROinform (2018), figures 18 and 20; authors’ transcription of graph labels. Selected markets only; underlying NBS series may overlap the primary data.')
p('Product perishability offers another hypothesis. Using 2010–2013 calendar years, on average the three largest shipment months accounted for 57.5% of HS 0808 annual volume and 76.8% of HS 0809 annual volume. For July–October the corresponding averages were 51.5% and 89.5%. Shorter marketing periods could increase the urgency of finding nearby alternative buyers. Crop timing and harvest size may explain the same pattern. Actual storage inventories, quality and shipment-level product codes would be required for a stronger test.')
p('Product mix is also a limitation: HS 0808 includes pears and quinces and HS 0809 includes cherries, apricots and peaches as well as plums. The separate calendar-year comparisons are consistent with apples and plums participating in the contrasting adjustment; but do not quantify plums’ contribution to the full HS 0809 difference. The primary dataset cannot establish the relative role of each subheading. A harmonized monthly HS6 panel and verified concordances would be necessary to separate those contributions.')
page()
h2('5.8 How much can Belarus explain?')
cite('In matched July–June years, recorded Moldovan HS 0808 exports to Belarus rose by 72.4 thousand tonnes and Russia’s Belarus-attributed apple and pear imports rose by 229.6 thousand tonnes. Their increment ratio is 31.5%. Under the restrictive accounting scenario that all extra domestic-origin Moldovan shipments reached Russia in the same year, the newly diverted shipments could account for at most that proportion of the net rise. If previously exported quantities also changed their onward destination, this ratio is not a strict bound on total Moldovan-origin flows. A more generous same-year level comparison is 78,597/423,650 = 18.6% in 2014/15. Both comparisons ignore inventories, other routes and reclassification and include quinces in the numerator.','USDA FAS, Fresh Deciduous Fruit Annual (2016), tables 1 and 4; NBS export data.','https://apps.fas.usda.gov/newgainapi/api/report/downloadreportbyfilename?filename=Fresh+Deciduous+Fruit+Annual_Moscow+ATO_Russian+Federation_11-22-2016.pdf','Fresh Deciduous Fruit Annual')
bb=pd.read_csv(O/'bounds.csv')
table('Table 8. Scale of the Belarus corridor (thousand tonnes)',['Marketing year','MDA→BLR HS 0808','Russia imports from BLR (apple + pear)','Level ratio (%)'],[[year(int(a.MY)),f'{a.mda_BLR_tonnes/1000:.1f}',f'{a.russian_BLR_apple_pear_tonnes/1000:.1f}',pc(a.level_ratio)] for _,a in bb.iterrows()],[1.3,1.5,2.45,1.25],'Source: NBS and FAS; July–June. Same-year accounting scenarios, not shipment matches.')
p('The timing also provides a falsification of a simple post-2014 explanation. In the Russian apple market, Belarus’s reported share rose from 3.28% in 2012/13 to 13.76% in 2013/14, before the July restrictions. Its reported volume rose by 122.5 thousand tonnes while Russian imports attributed directly to Moldova were essentially unchanged (+14 tonnes) and Moldova’s HS 0808 shipments to Belarus rose only 4.2 thousand tonnes.')
a=pd.read_csv(O/'russian_apple_supplier_changes.csv').query('MY==2013 or MY==2014')
keys=['World','Belarus','Moldova','Poland','Serbia','China','Azerbaijan','Other_unlisted_or_listed']
rows=[[k.replace('Other_unlisted_or_listed','All other suppliers')]+[f'{b[k]/1000:+.1f}' for _,b in a.iterrows()] for k in keys]
table('Table 9. Change in Russia’s reported apple imports (thousand tonnes)',['Supplier','2013/14 − 2012/13','2014/15 − 2013/14'],rows,[2.4,2.05,2.05],'Source: FAS 2015 table 2 and 2016 table 1. “Other” is world less the listed suppliers; the change sums reconcile.')
p('Poland’s volume declined by 216.4 thousand tonnes in the pre-restriction year as the Russian market shrank. Belarus and Serbia gained volume; China and Azerbaijan lost volume. These simultaneous changes do not identify which supplier Belarus displaced, much less the true origin of its apples. They reject the claim that Belarus’s expansion began with Moldova’s restrictions.')
page()
h('6. Robustness, limitations and interpretation')
h2('6.1 What is established by the comparisons')
p('Value shares yield a similar qualitative contrast in regional exposure: HS 0808 remains much more dependent on the region than stone fruit. The longer August–December series shows that country HHI eventually reconcentrated for both groups; the stone-fruit outside-market growth nevertheless remained large. This distinction matters: shares can rise simply because the denominator shrinks, so the main outcomes include absolute volumes.')
p('Over two complete post-restriction August–June seasons, HS 0808 aggregate export revenue was $44.17 million, 48.1% below twice the 2013/14 baseline revenue of $42.54 million. Stone fruit revenue was $15.21 million compared with $20.17 million on the same basis, a decline of 24.6%. Although stone fruit developed more external outlets, neither product recovered its benchmark nominal revenue over the two seasons. ')
p('Seasonal forecast checks use last-season, historical-mean and historical-median forecasts. The acute direct Russian shortfall for both headings exceeded every preceding absolute forecast error under each rule. The Belarus–Kazakhstan increases were also exceptional. These tests show unusual timing, but there are few independent pre-periods; common demand, harvest and exchange-rate changes cannot be ruled out. ')
h2('6.2 Identification and remaining data needs')
p('The analysis is descriptive and accounting-based. Both fruit headings faced restrictions, and the available comparison countries and products are not verified as unaffected. Concurrent EU preferences, Russian restrictions on other suppliers, harvests, exchange rates and substitution spillovers prevent a clean causal counterfactual.')
p('A stronger mechanism test would require harmonized monthly HS6 flows, quota utilization, product quality, origin and final-purchaser records, and farm-level prices and costs. Aggregate customs values cannot distinguish prices from quality, composition or reporting changes, nor identify the share of shipments actually rerouted through intermediaries. Export revenue is not producer surplus.')
page()
h('7. Conclusion')
p('The 2014 Russian restrictions produced a sharp loss of direct access for Moldovan fruit exporters. The subsequent adjustment was neither uniform nor permanent. For apples, pears and quinces, alternative regional routes expanded substantially, apparently broader country diversification emerged, and direct Russian trade eventually dominated again. Stone fruit also initially relied on Belarus, but built sustained external sales and retained meaningful European outlets as direct Russian sales recovered.')
p('The distinction is apparent in absolute quantities, regional exposure and the late-2016 reversal. Limited apple/plum evidence is consistent with differences in alternative market access. The monthly Belarus checks establish broad-based declines in recorded unit values, while the decomposition cannot assign a robust contribution to route mix or within-route changes. Russian import data also show that Belarus’s expansion began before Moldova’s restrictions.')
p('The policy implication is that resilience should be evaluated in terms of volumes and values in viable alternative markets, their persistence, and recovery of export revenue, rather than a lower concentration statistic alone. The data show distinctly different adjustments among exposed fruit products; the degree to which quality, preferences, capacity and perishability caused those differences remains an open question.')
h('Data and reproducibility statement')
p('The replication archive contains the raw NBS extraction, audited long panel, Python code, numerical results, charts and source links. The Russian import matrices were checked against their cited USDA FAS tables, with 149 numeric entries and 42 unlisted cells reconciled across the two input extracts; 30 numeric entries from the World Bank table and AGROinform graphs were also checked. The monthly Belarus audit also reconciles 66 NBS cells. No transcription differences were found. The source audit does not certify the underlying trade statistics. The analysis is retrospective and not preregistered. AI tools assisted code, analysis and manuscript drafting.')
page()
h('References')
# Source report identifiers and hyperlinks are local bibliographic entries.
from docx.opc.constants import RELATIONSHIP_TYPE as RT
def hyperlink(z,label,url):
 link=OxmlElement('w:hyperlink');link.set(qn('r:id'),z.part.relate_to(url,RT.HYPERLINK,is_external=True))
 run=OxmlElement('w:r');pr=OxmlElement('w:rPr');clr=OxmlElement('w:color');clr.set(qn('w:val'),'0563C1');pr.append(clr);ul=OxmlElement('w:u');ul.set(qn('w:val'),'single');pr.append(ul);run.append(pr)
 t=OxmlElement('w:t');t.text=label;run.append(t);link.append(run);z._p.append(link)
def usda_ref():
 z=p('USDA Foreign Agricultural Service. Russian Federation: Fresh Deciduous Fruit Annual. ')
 z.paragraph_format.left_indent=Inches(.25);z.paragraph_format.first_line_indent=Inches(-.25);z.paragraph_format.space_after=Pt(4)
 srcs=pd.read_csv(I/'sources.csv').drop_duplicates('url')
 labels=['2010 (tables 5, 10)','2011 (tables 3, 9)','2013 (tables 5, 11)','2015 (table 2)','2016 (tables 1, 4, 7)']
 for i,(_,a) in enumerate(srcs.iterrows()):
  if i:z.add_run('; ')
  hyperlink(z,labels[i],a.url)
 z.add_run('. GAIN reports.')
for t in [
'AGROinform. 2018. Analiza internă și externă a sectorului producerii de fructe al Republicii Moldova. Chișinău. Figures 18–20, pp. 52–53.',
'Całus, Kamil. 2014. “Russian Sanctions against Moldova. Minor Effects, Major Potential.” OSW Commentary 152, November 6. https://www.osw.waw.pl/en/publikacje/osw-commentary/2014-11-06/russian-sanctions-against-moldova-minor-effects-major.',
'Caselli, Francesco, Miklós Koren, Milan Lisicky, and Silvana Tenreyro. 2020. “Diversification Through Trade.” Quarterly Journal of Economics 135 (1): 449–502. https://doi.org/10.1093/qje/qjz028.',
'Corsetti, Giancarlo, Banu Demir, and Beata Javorcik. 2025. “Trading around Geopolitics.” CEPR Discussion Paper 20625. https://cepr.org/publications/dp20625.',
'Crozet, Matthieu, and Julian Hinz. 2020. “Friendly Fire: The Trade Impact of the Russia Sanctions and Counter-Sanctions.” Economic Policy 35 (101): 97–146. https://doi.org/10.1093/epolic/eiaa006.',
'European Parliament and Council. 2014. Regulation (EU) No 1383/2014. Official Journal L 372. https://eur-lex.europa.eu/eli/reg/2014/1383/oj.',
'Fisman, Raymond, and Shang-Jin Wei. 2004. “Tax Rates and Tax Evasion: Evidence from ‘Missing Imports’ in China.” Journal of Political Economy 112 (2): 471–496. https://doi.org/10.1086/381476.',
'International Monetary Fund. 2014. Republic of Moldova: Second Post-Program Monitoring Discussions. Country Report 14/346, annex I. https://doi.org/10.5089/9781498374668.002.',
'Moldova Ministry of Economy. 2014. Informative Notes towards Tariff Quotas Provided in the DCFTA Context between Moldova and EU. https://old.mded.gov.md/sites/default/files/informative_notes.pdf.',
'Moldpres. 2015. “Moldovan Agriculture Minister Gives Details on Resumption of Apple Exports to Russia.” February 26.',
'National Bureau of Statistics of Moldova. Statbank. Monthly domestic-origin export extraction, 2010–2016. https://statbank.statistica.md/.',
'World Bank. 2015. Rapid Assessment of the Horticulture Industry in Moldova. March. World Bank document 117436.',
'World Trade Organization. 2021. World Trade Report 2021: Economic Resilience and Trade.'
]: 
 if t.startswith('World Bank.'):usda_ref()
 ref(t)
d.core_properties.title='Diversification or Displacement? Differential fruit-export adjustment after Moldova’s 2014 Russian trade restrictions';d.core_properties.author='Jason Brownlow'
d.save(out)
skill=Path('/opt/codex/skills/builtins/documents');py=os.environ['CODEX_PRIMARY_RUNTIME_PYTHON']
for i,(m,src,url,link) in enumerate(notes):
 tmp=P/f'_note_{i}.docx'
 subprocess.run([py,str(skill/'scripts/insert_note.py'),str(out),'--kind','footnote','--marker',m,'--text',src,'--link-text',link,'--link-url',url,'--out',str(tmp)],check=True,stdout=subprocess.DEVNULL);tmp.replace(out)
print(out,'notes',len(notes))
