import streamlit as st
import pandas as pd

st.set_page_config(page_title='USF EE Academic Planner', layout='wide')
# Sample 2025 workbook required coursework; elective definitions from 2025–26 catalog.
required = [('ENC 3246','Communication for Engineers',3),('EGN 3615','Engineering Econ Social/Global',3),('EGN 3443','Probability and Statistics',3),('EEE 3394','EE Science I',3),('EEL 3472C','EE Science II',4),('EEL 2161','Programming with C',3),('EEL 3705','Digital Circuits',3),('EEL 3705L','Digital Circuits Lab',1),('EGN 3373','Electrical Systems I',3),('EEL 3115L','Laboratory I',1),('EGN 3374','Electrical Systems II',3),('EEL 4102','Signals and Systems',3),('EEL 3163C','Computer Tool Lab',1),('EGN 3420','Engineering Analysis',4),('EGS 2070','PFE I',1),('EGS 3071','PFE II',1),('EGS 3072','PFE III',1),('EEL 4835','Programming Design',3),('EEL 4906','EE Design I',3),('EEL 4914','EE Design II',3)]
core = {'EEE 3302':'Electronics I','EEL 4512C':'Introduction to Communication Systems','EGN 3375':'Electromechanical Systems','EEL 4657':'Linear Control Systems','EEE 4351C':'Semiconductor Devices','EEL 4423C':'Wireless Circuits and Systems Design Lab'}
tracks = {
'Bioelectrical Systems':('EEE 3302',{'EEE 4215':'Biomedical Optical Spectroscopy and Imaging','EEE 4260C':'Bioelectricity','EEE 4271':'Bioelectronics','EEE 4410':'System on a Chip','EEE 4506':'Biomedical Image Processing'},{'EEL 3116L':('Laboratory II',1)}),
'Communication Systems':('EEL 4512C',{'EEE 4423':'Quantum Computing and Communications','EEE 4746':'Wireless Mobile Computing and Security','EEL 4423C':core['EEL 4423C'],'EEL 4540':'Radar Systems','EEL 4595':'Mobile and Personal Communication','EEL 4727C':'DSP with Field Programmable','EEL 4756':'Digital Signal Processing'},{'EEL 4513L':('Wireless Communication Systems Lab',3),'EEL 4743L':('Microprocessor Lab',1),'EEL 4423C':(core['EEL 4423C'],3),'EEL 4727C':('DSP with Field Programmable',3)}),
'Energy, Power and Sustainability':('EGN 3375',{'EEL 4212':'Energy Delivery Systems','EEL 4214':'Electric Distribution Systems','EEL 4224':'Electric Machines and Drives','EEL 4241':'Power Electronics','EEL 4251':'Power System Analysis','EEL 4252':'Power Systems II','EEL 4271':'Power System Protection','EEL 4283':'Sustainable Energy'},{'EEL 4206L':('Electromechanical Energy System Lab',1)}),
'Mechatronics, Robotics and Embedded Systems':('EEL 4657',{'EEL 3100':'Network Analysis and Design','EEL 4663':'Applied Robotics','EEL 4680':'Applied Mechatronics','EEL 4740':'Embedded Systems','EEL 4744':'Microprocessor Principles and Applications'},{'EEL 4657L':('Linear Control Systems Lab',1),'EEL 4743L':('Microprocessor Lab',1)}),
'Micro and Nano-scale Systems':('EEE 4351C',{'EEE 3302':core['EEE 3302'],'EEE 4274':'MEMS I','EEE 4359':'Analog CMOS VLSI Design','EEL 4567':'Electro-Optics'},{'EEL 3116L':('Laboratory II',1)}),
'Wireless Circuits and Systems':('EEL 4423C',{'EEL 4420':'RF and Microwave Measurements','EEL 4421':'RF/Microwave Circuits I','EEL 4422':'RF/Microwave Circuits II','EEL 4461':'Antenna Theory','EEL 4540':'Radar Systems','EEL 4513L':'Wireless Communication Systems Lab'},{}),
'Systems and Security':('EEL 4512C',{'EEE 4746':'Wireless Mobile Computing and Security','EEE 4748':'Cryptography and Data Security','EEE 4774':'Data Analytics','EEL 4782':'Data Networks and Systems and Security','EEL 4872':'AI and Security in Cyber Physical Systems'},{'EEL 4743L':('Microprocessor Lab',1)})}
terms=['Unassigned']+[f'{s} {y}' for y in range(2020,2035) for s in ['Spring','Summer','Fall']]
rows=[]; missing=[]
all_electives={c:(n,3) for c,n in core.items()}
for _, electives, labs in tracks.values():
    all_electives.update({c:(n,3) for c,n in electives.items()}); all_electives.update(labs)

def entry(group,key,options,fixed=None):
    a,b,c=st.columns([5,1,2]); codes=list(options)
    code=fixed if fixed else a.selectbox(key,['']+codes,format_func=lambda x:f'{x} — {options[x][0]}' if x else 'Select course',key=key)
    if fixed: a.write(f'{code} — {options[code][0]}')
    if not code: missing.append(key); b.write('—'); return None
    name,credits=options[code]
    if code=='EEL 4420': credits=b.selectbox('Credits',[2,3],index=1,key=key+'credits')
    else: b.write(f'{credits} cr.')
    term=c.selectbox('Semester',terms,key=key+'term',label_visibility='collapsed')
    rows.append(dict(Group=group,Course=code,Title=name,Credits=credits,Semester=term)); return code

st.title('USF | EE Academic Planner')
st.caption('Prototype: sample 2025 worksheet + 2025–26 catalog elective lists. Not an official degree audit.')
left,right=st.columns([3,2])
with left:
    with st.expander('Required EE coursework',expanded=True):
        for code,name,cr in required: entry('Required',code,{code:(name,cr)},fixed=code)
    with st.expander('Core electives',expanded=True):
        chosen=[entry('Core',f'Core elective {i+1}',{c:(n,3) for c,n in core.items()}) for i in range(4)]
    selected_tracks=[]
    for i in (1,2):
        with st.expander(f'Technical track {i}',expanded=True):
            t=st.selectbox('Track',['']+list(tracks),key=f'track{i}'); selected_tracks.append(t)
            if not t: missing.append(f'Track {i}'); continue
            gateway, electives,labs=tracks[t]
            if gateway not in chosen: st.warning(f'Gateway not selected among core electives: {gateway}')
            for j in (1,2):
                code=entry(f'Track {i}',f'Track {i} elective {j}',{c:(n,3) for c,n in electives.items()})
                if code=='EEL 4420' and rows[-1]['Credits']<3: st.warning('Confirm whether this 2-credit selection meets the track minimum.')
            if labs: entry(f'Track {i}',f'Track {i} lab',labs)
            else: st.info('Lab included in gateway; no separate track lab.')
    with st.expander('Technical electives',expanded=True):
        count=st.number_input('Number of elective slots',0,20,6)
        for i in range(count): entry('Technical',f'Technical elective {i+1}',all_electives)
with right:
    st.subheader('Live plan summary')
    df=pd.DataFrame(rows)
    duplicates=df[df.Course.duplicated(keep=False)].Course.unique().tolist()
    unique=df.drop_duplicates('Course')
    elective=unique[unique.Group!='Required'].Credits.sum()
    a,b=st.columns(2); a.metric('Elective credits (unique)',f'{elective} / 40'); b.metric('Remaining elective credits',max(0,40-elective))
    st.metric('Total selected credits (unique)',int(unique.Credits.sum()))
    if duplicates: st.error('Duplicate selections: '+', '.join(duplicates))
    if selected_tracks[0] and selected_tracks[0]==selected_tracks[1]: st.error('Select two different tracks.')
    if missing: st.warning('Unfilled slots: '+', '.join(missing))
    st.caption('Technical elective slots are optional once credit requirements are satisfied. Totals below include all selections; resolve duplicates before relying on them.')
    for term in terms[1:]+['Unassigned']:
        sub=df[df.Semester==term]
        if len(sub):
            st.markdown(f'**{term} — {sub.Credits.sum()} credits**')
            st.dataframe(sub[['Course','Title','Credits']],hide_index=True,use_container_width=True)
    st.download_button('Export plan (CSV)',df.to_csv(index=False),'ee_plan.csv','text/csv')
    st.info('Prerequisites, actual offerings, transfer credits, substitutions and full degree eligibility are not checked. Technical elective menu is limited to catalog core/track courses.')
