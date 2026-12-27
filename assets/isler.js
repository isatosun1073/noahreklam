// Marka ve iş listesi. d: Drive video kimliği, y: yatay video, v: kısa sessiz önizleme
const M=[
{k:'y2k',ad:'Y2K Apparel',is:'Giyim markası için 3D reklam filmleri',f:[
 {t:'Runaway 27',i:'y2k-runaway',d:'1-3dT35PL3AAHbsQVxHppnAJXEoK1hein'},{t:'31 Aralık 1999',i:'y2k-1999',d:'1jaa5-Iq9Gc8wunMWO7Afffi4d35AWg0m'},{t:'Night Shift',i:'y2k-vitrin',d:'1Fel1V0HkWRv8Qs4D9FywNRIbSfzM0wth'},{t:'Hayalet sokakta',i:'y2k-hayalet',d:'1OtcZrhUMqPoW2uYrlEpiAbCynmLHn7we'},{t:'Be Nobody',i:'y2k-erkek',d:'1651-uGefS0lWEoYBIdohK3oYvLsOIPBE'},{t:'No Body, All Style',i:'y2k-kadin',d:'1bUmKpmyLXirddi975H411Aej-ja2wTAY'},{t:'Built to Move',i:'y2k-ghost',d:'1NGC85JPo5FRuMoNPxh5ZlHF4FURu69fY'},{t:'Dev kapüşonlu',i:'y2k-dev',d:'15QOSZw0WUMl91MgX9rcrHUTG5M11nMbu'}]},
// Paxito filmleri Drive'a yüklenince d alanları dolacak; film listesi boşken bu marka sayfada görünmez
{k:'paxito',ad:'Paxito Chips',is:'Mısır cipsi için 30 saniyelik reklam filmleri',f:[]},
{k:'judy',ad:'Judy Energy',is:'Enerji içeceği için ürün filmi',f:[{t:'Ürün filmi',i:'judy',d:'11RSpbVXSn82SUDVQNOkD6BLOgC3f4ux6'}]},
{k:'ozdiyarbakir',ad:'Öz Diyarbakır Ocakbaşı',is:'Cebbar Usta belgeseli ve lezzet filmleri',f:[{t:'Cebbar Usta belgeseli',i:'cebbar',d:'1liKjcgUg86-2lBxWC-XG6Ybdj4OLkKWR'},{t:'Lezzet filmi',i:'ozd1',y:1,d:'1Gv07VY7AN7USuwlmtCRwMylpEF65D2M3'},{t:'Sofra kuruluyor',i:'ozd2',d:'1pLQGnx5LI6nqPVshuuzzLc86CgKJcm24'}]},
{k:'royal',ad:'Royal Home',is:'Mobilya koleksiyonu için 3D filmler',f:[{t:'Dolap filmi',i:'royal-dolap',d:'1EwnFLQjBuW-Dnt_5OaScTDDzFpOuRYZq'},{t:'Sahil villası',i:'royal1',d:'178LP1L7fb0Onxv2HXKy5aszqpqll3sAS'},{t:'Orman evi',i:'royal2',d:'1wQL4Qs5MX5Kb3wr8q17C1kh0-ojz3Dmf'},{t:'Kış bahçeli villa',i:'royal3',d:'1Ym8WkV3_rL8ythKU6K7lImSvGipP3BAR'},{t:'Gece penthouse',i:'royal4',d:'1tsVG91GIpc5ijzk_25l7yLFSXVbOI6Gx'}]},
{k:'pizzalive',ad:'Pizzalive',is:'Sosyal medya için seslendirmeli animasyonlar',f:[{t:'Pizzanın periyodik tablosu',i:'pizza-tablo',d:'1On_6Xntvk5DsW7r7hNg61eEkeZUwKqf_'},{t:'Pizza hava durumu',i:'pizza-hava',d:'1FH2MEQUcFzkqQB6_29iAjutWf3Sk_t3u'}]},
{k:'merychips',ad:'Merychips',is:'Kurumsal ürün filmi',f:[{t:'Kurumsal ürün filmi',i:'merychips',i2:'merychips2',y:1,d:'1dtVwYf7HkEUwF3kjUvvPxKNFCikJ4Kcx'}]},
{k:'vivaldi',ad:'Vivaldi Silopi',is:'Türkçe ve Arapça tanıtım filmi',f:[{t:'Türkçe tanıtım',i:'vivaldi-tr',d:'1QLT8R7RzRCXIEB-pXS0oEpAagCIma29g'},{t:'Arapça tanıtım',i:'vivaldi-ar',d:'10E-gyLPlNrwoDZupJb8rW4qIH_zJg1Ky'}]},
{k:'barvan',ad:'Barvan.co',is:'Nakliye platformu için Reels serisi',f:[{t:'Aracın boş mu dönüyor?',i:'barvan2',d:'1m0-Zl1rR5LF0LUoUvCQm7IwDMNVt7pZc'},{t:'Filonuz nerede?',i:'barvan1',d:'1OIVW3f2zCwXI9mi96v-0t-LLSk2b7QXc'},{t:'Sefer kârlı mı?',i:'barvan3',d:'1Zi6Ao7lKamCT4aUGxnPX2mwbZXVWYTO8'}]},
{k:'alizade',ad:'Alizade',is:'Restoran için hareketli yazı reklamı',f:[{t:'Açılış reklamı',i:'alizade',i2:'alizade2',y:1,d:'1otnRD2uh1gNSJXqm53KvjviDbLhTb8L_'}]},
{k:'scz',ad:'SCZ Sport',is:'İngilizce kurumsal tanıtım filmi',f:[{t:'İngilizce tanıtım',i:'scz',d:'1oxH5nkf0mfRhftcF4o4CS0-UUrQlReFK'}]},
{k:'sporgiy',ad:'Sporgiy',is:'Site ve mobil için banner tasarımları',f:[{t:'Haftanın kombini',i:'sg-m3',g:1},{t:'İndirim pazarı',i:'sg-m2',g:1},{t:'Eşofman altı modelleri',i:'sg-m10',g:1}]}
];
// Meta, TikTok ve Google reklamlarını yönettiğimiz markalar
const R=[{k:'venedik',ad:'Venedik Gelinlik'},{k:'paxito',ad:'Paxito Chips'},{k:'dp',ad:'D&P Perfumum'},{k:'gust',ad:'Guşt Döner'},{k:'sevda',ad:'Sevda Boutique Shoes'},{k:'saruhan',ad:'Saruhan Home'}];
// Her markanın dünyası: z zemin, y yazı, h hap rengi, s filmin şekli (dilim sayısı, derinlik), c etrafındaki parçalar [dosya, sol %, üst %, genişlik vw, açı]
const DUNYA={
merychips:{z:'#ff2e93',y:'#fff000',h:'#1b0fff',s:[6,.028],c:[['sutmisir',-10,24,30,-16],['kokteyl',77,22,30,14],['stick',76,55,29,-10],['hediyeli',-9,57,29,12]]},
y2k:{z:'#c6ff2b',y:'#2412ff',h:'#ff3d1f',s:[4,.03],c:[['ayakkabi',50,64,56,-14],['kapuson',-2,36,22,-7],['e-y2k',62,31,40,12]]},
paxito:{z:'#7a2cff',y:'#ffe600',h:'#ff4310',s:[7,.03],c:[['paxkirmizi',-10,26,31,-14],['paxlimon',77,24,30,13],['paxpeynir',76,56,30,-9],['paxordek',-9,58,30,11]]},
judy:{z:'#ff4310',y:'#ffe600',h:'#170500',s:[10,.025],c:[['kutu',2,32,18,-14],['kutu',80,54,18,16]]},
pizzalive:{z:'#ffcb00',y:'#d8110d',h:'#0b7d35',s:[3,.04],c:[['pizza',-24,50,52,0],['pz',76,24,26,13],['e-pizzalive',52,72,46,-9]]},
ozdiyarbakir:{z:'#079a43',y:'#ffd0ea',h:'#c80f1b',s:[8,.03],c:[['kase1',-22,28,44,0],['kase2',74,52,44,0],['kase3',-14,63,34,0]]},
barvan:{z:'#1f49ff',y:'#ffe21a',h:'#ff2e93',s:[2,.02],c:[['kamyon',-16,68,74,-4],['tabela',66,22,34,10]]},
royal:{z:'#93dcff',y:'#08495a',h:'#ff4310',s:[2,.05],c:[['dolap',1,30,19,-10],['dolap',81,48,19,9]]},
vivaldi:{z:'#43170b',y:'#ff9fd3',h:'#ffcb00',s:[12,.02],c:[['e-vivaldi',52,68,50,-10]]},
alizade:{z:'#121212',y:'#ffdb16',h:'#ff4310',s:[6,.028],c:[['e-alizade',-8,66,56,-9]]},
scz:{z:'#ff8000',y:'#3c0a68',h:'#ffffff',s:[5,.035],c:[['e-scz',2,58,24,-10]]},
sporgiy:{z:'#c9b6ff',y:'#130a2e',h:'#ff3d1f',s:[4,.03],c:[['e-sporgiy',76,54,22,12]]}};
const YAGMUR=['sutmisir','pizza','kutu','ayakkabi','stick','paxordek','tabela','kase3','hediyeli','kokteyl','kamyon','paxpizza','pz','sinema','kase1','paxlimon','e-y2k','paxkirmizi','kutu','pizzacips','e-merychips','paxpeynir','kase2','e-paxito','kapuson','e-ozdiyarbakir','pizza','elbise','e-scz','stick','dolap','e-gust','sutmisir','tabela'];
const ORAN={"paxito1": 0.5625, "paxito2": 0.5625, "paxito3": 0.5625, "paxito4": 0.5625, "y2k-runaway": 0.5625, "y2k-1999": 0.5625, "y2k-vitrin": 0.5625, "y2k-hayalet": 0.5625, "y2k-erkek": 0.5625, "y2k-kadin": 0.5625, "y2k-ghost": 0.5625, "y2k-dev": 0.5625, "judy": 0.5625, "cebbar": 0.5625, "ozd1": 1.7781, "ozd2": 0.5625, "royal-dolap": 0.5625, "royal1": 0.5625, "royal2": 0.5625, "royal3": 0.5625, "royal4": 0.5625, "pizza-tablo": 0.5625, "pizza-hava": 0.5625, "merychips": 1.7781, "vivaldi-tr": 0.5625, "vivaldi-ar": 0.5625, "barvan2": 0.5625, "barvan1": 0.5625, "barvan3": 0.5625, "alizade": 1.7781, "scz": 0.5625, "sg-m3": 0.9078, "sg-m2": 0.9078, "sg-m10": 0.9078};
