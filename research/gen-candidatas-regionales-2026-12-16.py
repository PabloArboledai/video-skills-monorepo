#!/usr/bin/env python3
# Genera candidatas-regionales-2026-12-16.tsv
# Columnas: nombre, pais, url, espanol, categoria
# Solo instituciones/cadenas legitimas: filmotecas/cinematecas regionales y
# TV autonómica/regional/municipal/provincial/estatal pública o local legítima.
# Prioridad español: España + América Latina primero.
import csv, pathlib
from urllib.parse import urlparse

rows = []
def add(nombre, pais, url, espanol, categoria):
    rows.append((nombre, pais, url, espanol, categoria))

# A. España: filmotecas regionales/municipales/provinciales (18)
for n,u,e in [
 ("Filmoteca Española","https://www.cultura.gob.es/cultura/areas/cine/mc/fe/portada.html","si"),
 ("Filmoteca de Catalunya","https://www.filmoteca.cat","parcial"),
 ("Filmoteca Vasca - Euskadiko Filmategia","https://www.filmotecavasca.com","si"),
 ("Filmoteca de Andalucía","https://www.juntadeandalucia.es/cultura/filmotecadeandalucia","si"),
 ("Filmoteca Valenciana - IVC","https://ivc.gva.es","parcial"),
 ("Filmoteca de Extremadura","https://filmotecaextremadura.juntaex.es","si"),
 ("Filmoteca de Castilla y León","https://www.filmotecacyl.es","si"),
 ("Filmoteca Regional de Murcia Francisco Rabal","https://www.filmotecamurcia.com","si"),
 ("Filmoteca de Navarra","https://www.filmotecanavarra.com","si"),
 ("Filmoteca de Cantabria","https://www.filmotecacantabria.es","si"),
 ("Filmoteca de Albacete","https://www.filmotecaalbacete.com","si"),
 ("Filmoteca de Zaragoza","https://www.zaragoza.es/sede/portal/cultura/filmoteca","si"),
 ("Filmoteca Canaria","https://www.gobiernodecanarias.org/cultura/filmotecacanaria","si"),
 ("Arxiu del So i de la Imatge de Mallorca","https://www.conselldemallorca.net","parcial"),
 ("Filmoteca de Asturias","https://www.asturias.es","si"),
 ("Filmoteca de La Rioja","https://www.larioja.org","si"),
 ("Centro Galego de Artes da Imaxe - Filmoteca de Galicia","https://www.cgai.xunta.gal","parcial"),
 ("Fototeca de la Diputación de Huesca","https://www.dphuesca.es","si"),
]: add(n,"España",u,e,"filmoteca_regional")

# B. España: TV autonómica (17)
for n,u,e in [
 ("3Cat / TV3 (CCMA)","https://www.3cat.cat","parcial"),
 ("Telemadrid","https://www.telemadrid.es","si"),
 ("Canal Sur (RTVA)","https://www.canalsur.es","si"),
 ("EITB / ETB","https://www.eitb.eus","si"),
 ("TVG (CRTVG)","https://www.crtvg.gal","parcial"),
 ("À Punt","https://www.apuntmedia.es","parcial"),
 ("Aragón TV","https://www.aragontelevision.es","si"),
 ("CMM Castilla-La Mancha Media","https://www.cmmedia.es","si"),
 ("Canal Extremadura","https://www.canalextremadura.es","si"),
 ("TPA Asturias (RTPA)","https://www.rtpa.es","si"),
 ("IB3","https://www.ib3.org","parcial"),
 ("Televisión Canaria (RTVC)","https://www.rtvc.es","si"),
 ("La 7 Región de Murcia","https://www.la7tv.es","si"),
 ("CyLTV Castilla y León Televisión","https://www.cyltv.es","si"),
 ("Navarra Televisión","https://www.navarratelevision.es","si"),
 ("Televisión Melilla","https://www.tvmelilla.es","si"),
 ("Radio Televisión Ceuta","https://www.rtvce.es","si"),
]: add(n,"España",u,e,"tv_autonomica")

# C. España: TV municipal/local/provincial (45)
for n,u,e in [
 ("betevé Barcelona","https://beteve.cat","parcial"),
 ("Canal Málaga","https://www.canalmalaga.es","si"),
 ("Onda Cádiz","https://www.ondacadiz.es","si"),
 ("7 TV Andalucía","https://www.7tvandalucia.es","si"),
 ("TeleBilbao","https://www.telebilbao.es","si"),
 ("Hamaika Telebista","https://hamaika.eus","parcial"),
 ("Televigo","https://www.televigo.com","parcial"),
 ("Telemiño Ourense","https://www.telemino.com","parcial"),
 ("Telelugo","https://www.telelugo.tv","parcial"),
 ("Canal Rías Baixas","https://www.canalriasbaixas.com","parcial"),
 ("Correo TV Galicia","https://www.correotv.es","si"),
 ("TG7 Televisión Municipal de Granada","https://www.tg7.es","si"),
 ("Interalmería TV","https://www.interalmeria.tv","si"),
 ("Teleonuba Huelva","https://www.teleonuba.es","si"),
 ("Huelva TV","https://www.huelvatv.com","si"),
 ("101 TV Málaga","https://www.101tv.es","si"),
 ("RTV Marbella","https://www.rtvmarbella.tv","si"),
 ("Fuengirola TV","https://www.fuengirolatv.com","si"),
 ("Levante TV Valencia","https://www.levantetv.es","si"),
 ("7 TeleValencia","https://www.7televalencia.com","si"),
 ("Alacantí TV","https://www.alacantitv.com","parcial"),
 ("Información TV Alicante","https://www.informaciontv.es","si"),
 ("Mediterráneo TV Castellón","https://www.mediterraneotv.es","si"),
 ("Popular TV Región de Murcia","https://www.populartvrm.es","si"),
 ("TeleCartagena","https://www.telecartagena.es","si"),
 ("Imás TV Castilla-La Mancha","https://www.imastv.es","si"),
 ("TeleToledo","https://www.teletoledo.es","si"),
 ("La 8 Burgos","https://www.la8burgos.es","si"),
 ("La 8 León","https://www.la8leon.es","si"),
 ("La 8 Valladolid","https://www.la8valladolid.es","si"),
 ("La 8 Salamanca","https://www.la8salamanca.es","si"),
 ("Huesca TV","https://www.huescatv.com","si"),
 ("Canal 6 Navarra","https://www.canal6navarra.com","si"),
 ("Xaloa Telebista","https://www.xaloatelebista.eus","parcial"),
 ("TVR Televisión Rioja","https://www.tvrioja.es","si"),
 ("Badalona Comunicació","https://www.badalonacomunicacio.cat","parcial"),
 ("Televisió de Girona","https://www.tvgirona.com","parcial"),
 ("Canal Taronja","https://www.canaltaronja.cat","parcial"),
 ("Canal Reus","https://www.canalreus.cat","parcial"),
 ("Vallès Visió","https://www.vallesvisio.cat","parcial"),
 ("ETV Llobregat","https://etv.cat","parcial"),
 ("Olot TV","https://www.olot.tv","parcial"),
 ("Lleida TV","https://www.lleidatv.cat","parcial"),
 ("TAC12 Tarragona","https://www.tac12.tv","parcial"),
 ("8madrid TV","https://www.8madrid.tv","si"),
]: add(n,"España",u,e,"tv_municipal")

# D. América Latina: cinematecas/filmotecas (30)
for n,p,u,e in [
 ("Cineteca Nacional de México","México","https://www.cinetecanacional.net","si"),
 ("Filmoteca de la UNAM","México","https://www.filmoteca.unam.mx","si"),
 ("IMCINE - Instituto Mexicano de Cinematografía","México","https://www.imcine.gob.mx","si"),
 ("Cineteca Nuevo León - CONARTE","México","https://www.conarte.org.mx","si"),
 ("Cineteca FICG Jalisco","México","https://www.ficg.mx","si"),
 ("Sistema de Información Cultural - Cinetecas de México","México","https://sic.cultura.gob.mx","si"),
 ("Cinemateca de Bogotá","Colombia","https://www.cinematecadebogota.gov.co","si"),
 ("Fundación Patrimonio Fílmico Colombiano","Colombia","https://patrimoniofilmico.org.co","si"),
 ("Museo del Cine de Buenos Aires","Argentina","https://museodelcineba.org","si"),
 ("INCAA - Instituto Nacional de Cine y Artes Audiovisuales","Argentina","https://www.incaa.gob.ar","si"),
 ("Cineteca Nacional de Chile - Centro Cultural La Moneda","Chile","https://www.cclm.cl","si"),
 ("Cineteca Virtual Universidad de Chile","Chile","https://cinetecavirtual.uchile.cl","si"),
 ("Filmoteca PUCP","Perú","https://centroculturalpucp.com","si"),
 ("Cinemateca Uruguaya","Uruguay","https://www.cinemateca.org.uy","si"),
 ("Archivo Nacional de la Imagen y la Palabra - SODRE","Uruguay","https://sodre.gub.uy","si"),
 ("Fundación Cinemateca del Paraguay","Paraguay","https://www.cinefestpy.org","si"),
 ("Cinemateca Boliviana","Bolivia","https://www.cinematecaboliviana.net","si"),
 ("Cinemateca Nacional del Ecuador - Casa de la Cultura","Ecuador","https://casadelacultura.gob.ec","si"),
 ("Cinemateca de Cuba - ICAIC","Cuba","https://www.icaic.cu","si"),
 ("Cinemateca Dominicana - DGCINE","República Dominicana","https://dgcine.gob.do","si"),
 ("Centro de Cine de Costa Rica","Costa Rica","https://www.centrodecine.go.cr","si"),
 ("Cinemateca Universitaria UPNFM","Honduras","https://www.upnfm.edu.hn","si"),
 ("Cinemateca Brasileira","Brasil","https://www.cinemateca.org.br","no"),
 ("Museu da Imagem e do Som de São Paulo","Brasil","https://www.mis-sp.org.br","no"),
 ("Arquivo Nacional de Brasil","Brasil","https://www.arquivonacional.gov.br","no"),
 ("Instituto de Cultura Puertorriqueña - Archivo de Imágenes en Movimiento","Puerto Rico","https://www.icp.pr.gov","si"),
 ("Centro Nacional Autónomo de Cinematografía","Venezuela","https://www.cnac.gob.ve","si"),
 ("Instituto Nicaragüense de Cultura - Cinemateca Nacional","Nicaragua","https://www.inc.gob.ni","si"),
 ("CLAIM - Coordinadora Latinoamericana de Archivos de Imágenes en Movimiento","Internacional","https://claimnet.org","si"),
 ("OaxacaCine","México","https://www.oaxacacine.com","si"),
]: add(n,p,u,e,"cinemateca_regional")

# E. América Latina: TV regional/municipal/provincial/estatal (70)
for n,p,u,e in [
 # México estatal / pública regional (15)
 ("Canal Once","México","https://canalonce.mx","si"),
 ("Canal 22","México","https://www.canal22.org.mx","si"),
 ("TV UNAM","México","https://tv.unam.mx","si"),
 ("Capital 21 Ciudad de México","México","https://www.capital21.cdmx.gob.mx","si"),
 ("Radio y Televisión Mexiquense","México","https://radioytvmexiquense.mx","si"),
 ("Telemax Sonora","México","https://www.telemax.com.mx","si"),
 ("TVMÁS Veracruz","México","https://www.tvmas.mx","si"),
 ("TV4 Guanajuato","México","https://tv4.gob.mx","si"),
 ("SIZART Zacatecas","México","https://sizart.org.mx","si"),
 ("Radio y Televisión de Aguascalientes","México","https://www.ryta.gob.mx","si"),
 ("CORTV Oaxaca","México","https://www.cortv.gob.mx","si"),
 ("Radio y Televisión de Guerrero","México","https://rtg.gob.mx","si"),
 ("TVT Tabasco","México","https://www.tvt.gob.mx","si"),
 ("SQCS Quintana Roo","México","https://sqcs.gob.mx","si"),
 ("SICOM Puebla","México","https://sicom.gob.mx","si"),
 # Colombia regional/municipal (10)
 ("Canal Capital Bogotá","Colombia","https://www.canalcapital.gov.co","si"),
 ("Telemedellín","Colombia","https://www.telemedellin.tv","si"),
 ("Teleantioquia","Colombia","https://www.teleantioquia.co","si"),
 ("Telecaribe","Colombia","https://www.telecaribe.com.co","si"),
 ("Telepacífico","Colombia","https://telepacifico.com","si"),
 ("Telecafé","Colombia","https://www.telecafe.tv","si"),
 ("Canal TRO","Colombia","https://www.canaltro.com","si"),
 ("Canal Trece Colombia","Colombia","https://www.canal13.com.co","si"),
 ("Teleislas San Andrés","Colombia","https://www.teleislas.com.co","si"),
 ("Citytv Bogotá","Colombia","https://www.citytv.com.co","si"),
 # Argentina provincial/pública (8)
 ("TV Pública Argentina","Argentina","https://www.tvpublica.com.ar","si"),
 ("Canal 10 Córdoba - UNC","Argentina","https://www.canal10.com.ar","si"),
 ("Canal 10 Tucumán","Argentina","https://www.canal10tucuman.com.ar","si"),
 ("Canal 7 Mendoza","Argentina","https://www.canal7mendoza.com.ar","si"),
 ("Canal 12 Misiones","Argentina","https://www.canal12misiones.com.ar","si"),
 ("Lapacho TV Formosa","Argentina","https://www.lapachotv.com.ar","si"),
 ("Encuentro","Argentina","https://encuentro.gob.ar","si"),
 ("Pakapaka","Argentina","https://pakapaka.gob.ar","si"),
 # Chile regional (6)
 ("TVN Chile","Chile","https://www.tvn.cl","si"),
 ("UCV TV Valparaíso","Chile","https://www.ucvtv.cl","si"),
 ("TVU Concepción","Chile","https://www.tvu.cl","si"),
 ("UATV Temuco","Chile","https://www.uatv.cl","si"),
 ("Canal 9 Biobío","Chile","https://www.canal9.cl","si"),
 ("Antofagasta TV","Chile","https://www.antofagasta.tv","si"),
 # Resto América Latina (31)
 ("TV Perú","Perú","https://www.tvperu.gob.pe","si"),
 ("Ecuador TV","Ecuador","https://www.ecuadortv.ec","si"),
 ("TC Televisión Ecuador","Ecuador","https://www.tctelevision.com","si"),
 ("Ecuavisa","Ecuador","https://www.ecuavisa.com","si"),
 ("Red Uno Bolivia","Bolivia","https://www.reduno.com.bo","si"),
 ("Unitel Bolivia","Bolivia","https://unitel.bo","si"),
 ("ATB Bolivia","Bolivia","https://www.atb.com.bo","si"),
 ("Paraguay TV","Paraguay","https://www.paraguaytv.gov.py","si"),
 ("SNT Paraguay","Paraguay","https://www.snt.com.py","si"),
 ("Telefuturo Paraguay","Paraguay","https://www.telefuturo.com.py","si"),
 ("TV Ciudad Montevideo","Uruguay","https://tvciudad.uy","si"),
 ("Canal 5 Uruguay","Uruguay","https://www.canal5.com.uy","si"),
 ("Teledoce Uruguay","Uruguay","https://www.teledoce.com","si"),
 ("Venezolana de Televisión","Venezuela","https://www.vtv.gob.ve","si"),
 ("TVes Venezuela","Venezuela","https://www.tves.gob.ve","si"),
 ("Globovisión","Venezuela","https://www.globovision.com","si"),
 ("Cubavisión","Cuba","https://www.cubavision.icrt.cu","si"),
 ("Tele Rebelde","Cuba","https://www.telerebelde.icrt.cu","si"),
 ("Canal Habana","Cuba","https://www.canalhabana.icrt.cu","si"),
 ("RTVD República Dominicana","República Dominicana","https://rtvd.gob.do","si"),
 ("Telemicro República Dominicana","República Dominicana","https://www.telemicro.com.do","si"),
 ("Antena 7 República Dominicana","República Dominicana","https://www.antena7.com.do","si"),
 ("WIPR Puerto Rico","Puerto Rico","https://www.wipr.tv","si"),
 ("WAPA TV Puerto Rico","Puerto Rico","https://www.wapa.tv","si"),
 ("SINART Costa Rica","Costa Rica","https://sinart.go.cr","si"),
 ("SERTV Panamá","Panamá","https://www.sertv.gob.pa","si"),
 ("Guatevisión","Guatemala","https://www.guatevision.com","si"),
 ("TNH Honduras","Honduras","https://www.tnh.gob.hn","si"),
 ("Canal 6 Nicaragua","Nicaragua","https://www.canal6.com.ni","si"),
 ("Canal 10 El Salvador","El Salvador","https://www.canal10.gob.sv","si"),
 ("TV Cultura São Paulo","Brasil","https://tvcultura.com.br","no"),
]: add(n,p,u,e,"tv_regional")

# F. Europa: cinematecas regionales + TV regional (45)
for n,p,u in [
 ("Cinémathèque française","Francia","https://www.cinematheque.fr"),
 ("Cinémathèque de Toulouse","Francia","https://www.cinemathequetoulouse.com"),
 ("Cinémathèque de Grenoble","Francia","https://www.cinemathequedegrenoble.fr"),
 ("Cinémathèque de Bretagne","Francia","https://www.cinematheque-bretagne.fr"),
 ("Institut Lumière Lyon","Francia","https://www.institut-lumiere.org"),
 ("Forum des Images París","Francia","https://www.forumdesimages.fr"),
 ("CINEMATEK Bruselas","Bélgica","https://cinematek.be"),
 ("Cinémathèque suisse","Suiza","https://www.cinematheque.ch"),
 ("Cinemateca Portuguesa","Portugal","https://www.cinemateca.pt"),
 ("Fondazione Cineteca di Bologna","Italia","https://cinetecadibologna.it"),
 ("Cineteca Milano","Italia","https://www.cinetecamilano.it"),
 ("Museo Nazionale del Cinema Torino","Italia","https://www.museocinema.it"),
 ("La Cineteca del Friuli","Italia","https://www.cinetecadelfriuli.org"),
 ("Deutsche Kinemathek Berlín","Alemania","https://www.deutsche-kinemathek.de"),
 ("DFF Deutsches Filminstitut & Filmmuseum Frankfurt","Alemania","https://www.dff.film"),
 ("Arsenal Institut für Film und Videokunst Berlín","Alemania","https://www.arsenal-berlin.de"),
 ("Eye Filmmuseum Ámsterdam","Países Bajos","https://www.eyefilm.nl"),
 ("BFI National Archive","Reino Unido","https://www.bfi.org.uk"),
 ("IFI Irish Film Archive","Irlanda","https://ifi.ie"),
 ("Greek Film Archive - Tainiothiki","Grecia","https://www.tainiothiki.gr"),
 ("Bayerischer Rundfunk BR","Alemania","https://www.br.de"),
 ("WDR","Alemania","https://www.wdr.de"),
 ("NDR","Alemania","https://www.ndr.de"),
 ("SWR","Alemania","https://www.swr.de"),
 ("MDR","Alemania","https://www.mdr.de"),
 ("rbb Rundfunk Berlin-Brandenburg","Alemania","https://www.rbb-online.de"),
 ("hr Hessischer Rundfunk","Alemania","https://www.hr.de"),
 ("SR Saarländischer Rundfunk","Alemania","https://www.sr.de"),
 ("Radio Bremen","Alemania","https://www.radiobremen.de"),
 ("S4C Gales","Reino Unido","https://www.s4c.cymru"),
 ("STV Escocia","Reino Unido","https://stv.tv"),
 ("TG4 Irlanda","Irlanda","https://www.tg4.ie"),
 ("RTÉ Irlanda","Irlanda","https://www.rte.ie"),
 ("DR Dinamarca","Dinamarca","https://www.dr.dk"),
 ("SVT Suecia","Suecia","https://www.svt.se"),
 ("NRK Noruega","Noruega","https://www.nrk.no"),
 ("Yle Finlandia","Finlandia","https://yle.fi"),
 ("VRT Flandes","Bélgica","https://www.vrt.be"),
 ("RTBF Valonia","Bélgica","https://www.rtbf.be"),
 ("NPO Países Bajos","Países Bajos","https://npo.nl"),
 ("Omrop Fryslân","Países Bajos","https://www.omropfryslan.nl"),
 ("L1 Limburg","Países Bajos","https://www.l1.nl"),
 ("Omroep Brabant","Países Bajos","https://www.omroepbrabant.nl"),
 ("RTV Noord Groningen","Países Bajos","https://www.rtvnoord.nl"),
 ("AT5 Ámsterdam","Países Bajos","https://www.at5.nl"),
]:
    cat = "cinemateca_regional" if rows.__len__() < 200 else "tv_regional"
    add(n,p,u,"no",cat)
# corregir categorias F: primeras 20 cinemateca, resto tv_regional
for i in range(180,225):
    n,p,u,e,c = rows[i]
    rows[i] = (n,p,u,e,"cinemateca_regional" if i < 200 else "tv_regional")

# G. Resto del mundo (25)
for n,p,u,e,c in [
 ("Cinémathèque québécoise","Canadá","https://www.cinematheque.qc.ca","no","cinemateca_regional"),
 ("TVO Ontario","Canadá","https://www.tvo.org","no","tv_provincial"),
 ("Télé-Québec","Canadá","https://www.telequebec.tv","no","tv_provincial"),
 ("Knowledge Network Columbia Británica","Canadá","https://www.knowledge.ca","no","tv_provincial"),
 ("CBC Canadá","Canadá","https://www.cbc.ca","no","tv_regional"),
 ("APTN Canadá","Canadá","https://www.aptn.ca","no","tv_regional"),
 ("PBS","Estados Unidos","https://www.pbs.org","parcial","tv_regional"),
 ("GBH Boston","Estados Unidos","https://www.wgbh.org","parcial","tv_regional"),
 ("WNET Nueva York","Estados Unidos","https://www.wnet.org","parcial","tv_regional"),
 ("KQED San Francisco","Estados Unidos","https://www.kqed.org","parcial","tv_regional"),
 ("WTTW Chicago","Estados Unidos","https://www.wttw.com","parcial","tv_regional"),
 ("OPB Oregón","Estados Unidos","https://www.opb.org","parcial","tv_regional"),
 ("Arizona PBS","Estados Unidos","https://azpbs.org","parcial","tv_regional"),
 ("Twin Cities PBS Minnesota","Estados Unidos","https://www.tpt.org","parcial","tv_regional"),
 ("Anthology Film Archives Nueva York","Estados Unidos","https://www.anthologyfilmarchives.org","no","cinemateca_regional"),
 ("George Eastman Museum Rochester","Estados Unidos","https://www.eastman.org","no","cinemateca_regional"),
 ("ABC Australia","Australia","https://www.abc.net.au","no","tv_regional"),
 ("SBS Australia","Australia","https://www.sbs.com.au","parcial","tv_regional"),
 ("ACMI Melbourne","Australia","https://www.acmi.net.au","no","cinemateca_regional"),
 ("National Film and Sound Archive Australia","Australia","https://www.nfsa.gov.au","no","cinemateca_regional"),
 ("TVNZ Nueva Zelanda","Nueva Zelanda","https://www.tvnz.co.nz","no","tv_regional"),
 ("Korean Film Archive","Corea del Sur","https://www.koreafilm.or.kr","no","cinemateca_regional"),
 ("National Film Archive of Japan","Japón","https://www.nfaj.go.jp","no","cinemateca_regional"),
 ("Hong Kong Film Archive","Hong Kong","https://www.filmarchive.gov.hk","no","cinemateca_regional"),
 ("Asian Film Archive Singapur","Singapur","https://www.asianfilmarchive.org","no","cinemateca_regional"),
]: add(n,p,u,e,c)

assert len(rows) == 250, len(rows)
domains = []
for n,p,u,e,c in rows:
    assert u.startswith("https://"), u
    d = urlparse(u).netloc.lower()
    if d.startswith("www."): d = d[4:]
    domains.append(d)
assert len(set(domains)) == 250, [d for d in domains if domains.count(d)>1]

out = pathlib.Path.home()/"workspace/video-skills-main/sources/candidatas-regionales-2026-12-16.tsv"
out.parent.mkdir(parents=True, exist_ok=True)
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["nombre","pais","url","espanol","categoria"])
    w.writerows(rows)
from collections import Counter
print(out)
print("filas", len(rows), "dominios_distintos", len(set(domains)))
print("espanol", Counter(r[3] for r in rows))
print("categoria", Counter(r[4] for r in rows))
print("paises_top", Counter(r[1] for r in rows).most_common(12))
