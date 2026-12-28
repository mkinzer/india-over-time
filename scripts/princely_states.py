"""The princely states: which shapes make each one, when it came under British paramountcy, and the page the dates come from.
Shape parts: 'ohm:<relation id>' = OpenHistoricalMap; 'dist:<State>/<A>,<B>' = whole 2011 districts; 'rest:<group>' = land the
1914 atlas marks as princely that no named state covers. area = expected sq km around 1901, from
background knowledge and not looked up, so only good for spotting shapes that are badly wrong."""
W = 'https://en.wikipedia.org/wiki/'
EB = 'https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/'   # Encyclopaedia Britannica, 1911, on Wikisource
OHM = 'ohm'; DIST = 'dist'
def S(slug, name, parts, frm, page, summary, to=1947, area=None, note=None, minus=None, src=()):
    return dict(src=list(src), polity=slug, name=name, parts=parts.split(' + '), frm=frm, to=to, page=page, summary=summary, area=area, note=note, minus=minus)
R = 'dist:Rajasthan/'; M = 'dist:Madhya Pradesh/'; G = 'dist:Gujarat/'; H = 'dist:Himachal Pradesh/'
STATES = [
 # South and Deccan
 S('hyderabad-state', 'Hyderabad', 'ohm:2922156 + dist:Maharashtra/Amravati,Akola,Buldana,Washim,Yavatmal', 1804, 'Hyderabad_State', "The Nizam's dominions, here with Berar, which passed to British administration in 1853.", to=1853),
 S('hyderabad-state', 'Hyderabad', 'ohm:2922156', 1798, 'Hyderabad_State', "The Nizam's dominions, the most populous princely state, under a subsidiary alliance with the British from 1798.", area=214000),
 S('kingdom-of-mysore', 'Mysore', 'ohm:2922159', 1799, 'Kingdom_of_Mysore', 'Restored to the Wadiyar dynasty by the British after Tipu Sultan fell in 1799. British officials ran it from 1831 to 1881.', area=76300),
 S('travancore', 'Travancore', 'ohm:2922413', 1795, 'Travancore', 'Kingdom in the far south-west, allied to the East India Company by treaty from 1795.', area=18400, minus='cochin'),
 S('cochin', 'Cochin', 'dist:Kerala/Thrissur', 1795, 'Kingdom_of_Cochin', 'Small coastal kingdom that passed from Dutch to British protection.', area=3500),
 S('pudukkottai', 'Pudukkottai', 'dist:Tamil Nadu/Pudukkottai', 1800, 'Pudukkottai_state', 'The only princely state in the Tamil country, ruled by the Tondaimans.', area=2850),
 S('coorg', 'Coorg', 'ohm:2921972', 1790, 'Kingdom_of_Coorg', 'Hill kingdom under Company protection from 1790 until it was annexed in 1834.', to=1834),
 S('satara', 'Satara', 'ohm:2922468', 1818, 'Satara_State', "A small Maratha state left to Shivaji's line after 1818 and annexed when its ruler died without a natural heir.", to=1848),
 S('kolhapur', 'Kolhapur', 'ohm:2922008', 1818, 'Kolhapur_State', "Maratha state held by a junior branch of Shivaji's family.", area=7400),
 S('deccan-states', 'Deccan states', 'ohm:2922469 + ohm:2922470 + rest:deccan', 1819, 'Deccan_States_Agency', 'Small Maratha states of the western Deccan and Konkan, such as Sangli, Jath and Sawantwadi, shown together.', src=[W + 'Sangli_State'], note='The date is for Sangli, a protectorate from May 1819. Others came in at different times.'),
 # Central India
 S('kingdom-of-nagpur', 'Nagpur', 'ohm:2923410', 1818, 'Kingdom_of_Nagpur', "The Bhonsle Marathas' kingdom, a dependent state from 1818 until the British annexed it in 1853.", to=1853),
 S('gwalior', 'Gwalior', M+'Gwalior,Morena,Sheopur,Bhind,Shivpuri,Guna,Ashoknagar,Vidisha,Shajapur,Ujjain,Mandsaur,Neemuch', 1818, 'Gwalior_State', "The Scindias' state, the largest in central India.", area=64900, src=[EB + 'Gwalior'], note='The date is that of the 1818 treaty. British control became much tighter after the war of 1843.'),
 S('indore', 'Indore', M+'Indore,West Nimar', 1818, 'Indore_State', "The Holkars' state, in several scattered pieces that are simplified here.", area=24600),
 S('bhopal', 'Bhopal', M+'Bhopal,Sehore,Raisen', 1818, 'Bhopal_State', 'Ruled by four begums in turn for most of the years from 1819 to 1926.', area=17900),
 S('rewa', 'Rewa', M+'Rewa,Sidhi,Singrauli,Shahdol,Umaria,Anuppur', 1812, 'Rewa_State', 'The largest state in Baghelkhand, under British protection from 1812.', area=33700),
 S('central-india-states', 'Central India states', M+'Datia,Tikamgarh,Chhatarpur,Panna,Satna,Ratlam,Dhar,Jhabua,Alirajpur,Barwani,Dewas,Rajgarh + rest:central', 1818, 'Central_India_Agency', 'Dozens of smaller states in Malwa and Bundelkhand, such as Orchha, Panna, Dhar and Dewas, shown together.', src=[EB + 'Central_India'], note='The British guaranteed these states at the close of the Pindari War in 1818.'),
 # Rajputana
 S('jodhpur', 'Jodhpur', R+'Jodhpur,Barmer,Jalor,Pali,Nagaur', 1818, 'Jodhpur_State', 'Rathore kingdom of Marwar, the largest state in Rajputana.', area=90600),
 S('bikaner', 'Bikaner', R+'Bikaner,Churu,Ganganagar,Hanumangarh', 1818, 'Bikaner_State', 'Rathore desert kingdom in northern Rajputana.', area=60400),
 S('jaisalmer', 'Jaisalmer', R+'Jaisalmer', 1818, 'Kingdom_of_Jaisalmer', 'Bhati kingdom in the Thar desert, a British protectorate from December 1818.', area=41600),
 S('jaipur', 'Jaipur', R+'Jaipur,Dausa,Sikar,Jhunjhunun,Sawai Madhopur', 1818, 'Jaipur_State', 'Kachhwaha kingdom of eastern Rajputana, including Shekhawati.', area=40300),
 S('mewar', 'Mewar (Udaipur)', R+'Udaipur,Rajsamand,Chittaurgarh,Bhilwara', 1818, 'Kingdom_of_Mewar', 'Sisodia kingdom that accepted British suzerainty by treaty in January 1818.', area=32900),
 S('kota', 'Kota', R+'Kota,Baran,Jhalawar', 1817, 'Kota_State', 'Hada Rajput state in south-eastern Rajputana, before Jhalawar was split off in 1838.', to=1837),
 S('kota', 'Kota', R+'Kota,Baran', 1838, 'Kota_State', 'Hada Rajput state in south-eastern Rajputana.', to=1898),
 S('kota', 'Kota', R+'Kota,Baran,Jhalawar', 1899, 'Jhalawar_State', 'Hada Rajput state that got back most of Jhalawar in 1899. The small Jhalawar that remained is not drawn separately.', area=16800),
 S('bundi', 'Bundi', R+'Bundi', 1818, 'Bundi_State', 'Hada Rajput state, allied to the Company from February 1818.', area=5750),
 S('jhalawar', 'Jhalawar', R+'Jhalawar', 1838, 'Jhalawar_State', 'Carved out of Kota in 1838. The British broke it up again in 1899 and gave most of it back.', to=1898),
 S('alwar', 'Alwar', R+'Alwar', 1803, 'Alwar_State', 'State on the edge of the Delhi plain, one of the first in Rajputana to ally with the Company.', area=8100),
 S('bharatpur', 'Bharatpur', R+'Bharatpur', 1826, 'Bharatpur_State', 'Jat kingdom west of Agra.', area=5100),
 S('dholpur', 'Dholpur', R+'Dhaulpur', 1818, 'Dholpur_State', 'Small Jat state on the Chambal.', area=3000),
 S('karauli', 'Karauli', R+'Karauli', 1817, 'Karauli_State', 'Small Yadav Rajput state on the Chambal.', area=3200),
 S('tonk', 'Tonk', R+'Tonk', 1817, 'Tonk_State', 'State granted to Amir Khan, a Pindari leader. Its outlying parts are not shown.', area=6600),
 S('sirohi', 'Sirohi', R+'Sirohi', 1823, 'Sirohi_State', 'Deora Rajput state around Mount Abu.', area=5080),
 S('dungarpur', 'Dungarpur', R+'Dungarpur', 1818, 'Dungarpur_State', 'Small Sisodia state in southern Rajputana.', area=3750),
 S('banswara', 'Banswara', R+'Banswara', 1818, 'Banswara_State', 'Small Sisodia state in southern Rajputana.', area=5000),
 S('pratapgarh', 'Pratapgarh', R+'Pratapgarh', 1818, 'Pratapgarh_State', 'Small Sisodia state in southern Rajputana.', area=2300),
 # Gujarat
 S('baroda', 'Baroda', G+'Mahesana,Patan,Vadodara,Navsari,Amreli', 1802, 'Baroda_State', "The Gaekwads' state, in four separate blocks that are approximate here.", area=21000, src=[EB + 'Baroda'], note='The treaty of 1802 made Baroda dependent on the British instead of the Peshwa.'),
 S('kutch', 'Kutch', 'ohm:2922108', 1819, 'Cutch_State', 'Jadeja Rajput state beyond the Rann, under British suzerainty from 1819.', area=42700),
 S('junagadh', 'Junagadh', G+'Junagadh', 1807, 'Junagadh_State', 'Largest Muslim-ruled state in Kathiawar.', area=8500),
 S('nawanagar', 'Nawanagar', G+'Jamnagar', 1812, 'Nawanagar_State', 'Jadeja Rajput state on the Gulf of Kutch, under British protection from 1812.', area=9800),
 S('bhavnagar', 'Bhavnagar', G+'Bhavnagar', 1807, 'Bhavnagar_State', 'Gohil Rajput state on the Gulf of Cambay, a British protectorate from 1807.', area=7400),
 S('kathiawar-states', 'Kathiawar states', G+'Rajkot,Porbandar,Surendranagar + rest:kathiawar', 1807, 'Kathiawar_Agency', 'Around two hundred small states and estates in the peninsula, shown together.'),
 S('gujarat-states', 'Gujarat states', G+'Banas Kantha,Sabar Kantha,Narmada,The Dangs + rest:gujarat', 1820, 'Mahi_Kantha_Agency', 'Smaller states of mainland Gujarat, such as Palanpur, Idar and Rajpipla, shown together.'),
 # North
 S('kashmir-and-jammu', 'Jammu and Kashmir', 'ohm:2922316', 1846, 'Jammu_and_Kashmir_(princely_state)', 'Sold by the British to Gulab Singh in 1846, after the First Anglo-Sikh War.', to=1934, area=209500),
 S('kashmir-and-jammu', 'Jammu and Kashmir', 'ohm:2922316', 1935, 'Jammu_and_Kashmir_(princely_state)', 'Dogra kingdom, sold to Gulab Singh in 1846. From 1935 its Gilgit tehsil was leased to the British.', src=[W + 'Gilgit_Agency']),
 S('hunza', 'Hunza', 'ohm:2926487', 1891, 'Hunza_(princely_state)', 'Mountain kingdom allied to the British from 1891. It also accepted the suzerainty of the ruler of Kashmir and, for a time, paid tribute to China.'),
 S('nagar', 'Nagar', 'ohm:2926492', 1891, 'Nagar_(princely_state)', 'Mountain kingdom across the river from Hunza, under the British from 1891.'),
 S('phulkian-states', 'Patiala, Nabha and Jind', 'dist:Punjab/Patiala,Fatehgarh Sahib,Sangrur,Barnala,Mansa,Bathinda + dist:Haryana/Mahendragarh,Jind', 1809, 'Patiala_State', 'The Phulkian Sikh states, which took British protection against Ranjit Singh in 1809. Their many small pieces are simplified here.', area=18900),
 S('kapurthala', 'Kapurthala', 'dist:Punjab/Kapurthala', 1846, 'Kapurthala_State', 'Sikh state of the Ahluwalia family in the Jalandhar plain.', area=1630),
 S('faridkot', 'Faridkot', 'dist:Punjab/Faridkot', 1809, 'Faridkot_State', 'Small Sikh state in the southern Punjab.', area=1660),
 S('punjab-hill-states', 'Punjab hill states', H+'Shimla,Solan,Sirmaur,Kinnaur,Bilaspur', 1816, 'Simla_Hill_States', 'Small states in the hills around Simla, such as Sirmur, Bashahr and Bilaspur, shown together.', src=[EB + 'Simla'], note='Restored to their rulers after the war with the Gurkhas, which ended in 1816.'),
 S('chamba', 'Chamba', H+'Chamba', 1846, 'Chamba_State', 'Old hill kingdom on the upper Ravi.', area=8300),
 S('mandi', 'Mandi', H+'Mandi', 1846, 'Mandi_State', 'Hill state on the Beas, here with neighbouring Suket.', area=4000),
 S('tehri-garhwal', 'Tehri Garhwal', 'dist:Uttarakhand/Tehri Garhwal,Uttarkashi', 1815, 'Garhwal_Kingdom', "The western half of the old Garhwal kingdom, returned to its ruler after Nepal's defeat in 1815.", area=10900),
 S('rampur', 'Rampur', 'dist:Uttar Pradesh/Rampur', 1774, 'Rampur_State', 'Rohilla state left under British protection in 1774.', area=2300),
 S('nawab-of-awadh', 'Awadh', 'ohm:2848332', 1801, 'Oudh_State', 'The Nawabs, styled kings from 1819, kept a smaller Awadh after ceding half of it in 1801. The British annexed it in 1856.', to=1855),
 S('bahawalpur', 'Bahawalpur', 'ohm:bahawalpur', 1833, 'Bahawalpur_(princely_state)', 'State along the Sutlej, in a subsidiary alliance with the British from February 1833.', area=41200),
 S('khairpur', 'Khairpur', 'ohm:2857308', 1843, 'Khairpur_(princely_state)', 'The part of Sindh left to a Talpur ruler after the British conquest of 1843.', area=15700),
 S('kalat', 'Kalat', 'ohm:2922449 + ohm:2922439', 1876, 'Khanate_of_Kalat', 'Brahui khanate of Baluchistan, including Makran, under British paramountcy by the treaty of 1876.'),
 S('kharan', 'Kharan', 'ohm:2922441', 1884, 'Kharan_(princely_state)', 'Desert chiefdom of western Baluchistan.'),
 S('las-bela', 'Las Bela', 'ohm:2922440', 1876, 'Las_Bela_(princely_state)', 'Coastal state west of Karachi, protected under the 1876 treaty with Kalat.'),
 S('frontier-states', 'Chitral, Dir and Swat', 'rest:frontier', 1891, 'Chitral_(princely_state)', 'Mountain states on the north-west frontier, shown together.', note='The date is for Chitral. Dir and Swat came under British influence at other dates, not yet checked.'),
 # East
 S('sikkim', 'Sikkim', 'ohm:2922714', 1861, 'Kingdom_of_Sikkim', 'Himalayan kingdom, a British protectorate under the 1861 Treaty of Tumlong.', area=7300),
 S('cooch-behar', 'Cooch Behar', 'dist:West Bengal/Koch Bihar', 1773, 'Cooch_Behar_State', 'Koch kingdom that took Company protection against Bhutan in 1773.', area=3390, src=[EB + 'Kuch_Behar']),
 S('tripura', 'Tripura', 'ohm:2923675', 1809, 'Tripura_(princely_state)', 'Hill kingdom of the Manikya dynasty, called Hill Tippera by the British.', area=10600),
 S('khasi-states', 'Khasi states', 'ohm:2923710', 1833, 'Khasi_Hills', 'Some two dozen small Khasi chiefdoms, bound to the British by treaties.', src=[W + 'Tirot_Sing'], note='The date is the capture of Tirot Sing, who led the Khasi war of 1829 to 1833.'),
 S('manipur', 'Manipur', 'ohm:2923681', 1891, 'Manipur_(princely_state)', 'Meitei kingdom, brought under British control after the war of 1891.', area=21900),
 S('mayurbhanj', 'Mayurbhanj', 'dist:Odisha/Mayurbhanj', 1829, 'Mayurbhanj_State', 'Largest of the Orissa states.', area=11000),
 S('orissa-states', 'Orissa states', 'dist:Odisha/Kendujhar,Dhenkanal,Anugul,Nayagarh,Bauda,Sundargarh,Debagarh,Balangir,Subarnapur,Kalahandi + rest:orissa', 1803, 'Orissa_Tributary_States', 'Two dozen hill states inland from the Orissa coast, shown together.'),
 S('bastar', 'Bastar', 'dist:Chhattisgarh/Bastar,Dakshin Bastar Dantewada,Bijapur,Narayanpur,Uttar Bastar Kanker', 1853, 'Bastar_state', 'Large forest state, here with neighbouring Kanker. Before 1853 it lay under Nagpur.', area=37500, src=[W + 'Nagpur_kingdom'], note='The date is the British annexation of Nagpur. Britannica and Wikipedia do not say when Bastar itself came under the British.'),
 S('chhattisgarh-states', 'Chhattisgarh states', 'dist:Chhattisgarh/Surguja,Koriya,Jashpur,Raigarh,Kabeerdham,Rajnandgaon + rest:chhattisgarh', 1853, 'Eastern_States_Agency', 'Small states such as Surguja, Raigarh and Nandgaon, shown together. Before 1853 most lay under Nagpur.', src=[W + 'Nagpur_kingdom', W + 'Surguja_State'], note='The date is the British annexation of Nagpur. Surguja came under British protection earlier, in 1818.'),
]
