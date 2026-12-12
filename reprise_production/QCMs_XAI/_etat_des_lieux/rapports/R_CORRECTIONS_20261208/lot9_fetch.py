# Lot 9 (RE5) : télécharge les sources primaires dans sources/lot9/ (texte brut + en-tête SOURCE/RELEVÉ). Rejouable ; n'écrase pas un fichier existant.
import os, re, subprocess, sys, html as H, datetime
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources", "lot9"); os.makedirs(D, exist_ok=True)
URLS = {
 "actilyse_fi_ch": "https://arzneimittelinfo.ch/actilyse-219866/fachinformation",
 "valtrex_fi_ch": "https://arzneimittelinfo.ch/valtrex-220363/fachinformation",
 "monofer_fi_ch": "https://arzneimittelinfo.ch/monofer-223011/fachinformation",
 "prolastin_fi_ch": "https://arzneimittelinfo.ch/prolastin-218823/fachinformation",
 "isoniaz_tb_fi_ch": "https://arzneimittelinfo.ch/isoniaz-tb-223934/fachinformation",
 "sandostatin_fi_ch": "https://arzneimittelinfo.ch/sandostatin-219905/fachinformation",
 "jakavi_ip_ch": "https://arzneimittelinfo.ch/it/jakavi-233239/informazione-professionale",
 "lungenliga_tb_2024_de": "https://www.lungenliga.ch/sites/default/files/documents/hb_tb_de_241014.pdf",
 "lungenliga_tb_2021_en": "https://www.lungenliga.ch/sites/default/files/documents/handbuch_tb_en_18_01_21.pdf",
 "ssc_cephalees_2021": "https://www.pepra.ch/application/files/9716/9652/0717/SSC_Recommandations_therapeutiques_Revision_2021.pdf",
 "temesta_inj_readkong": "https://fr.readkong.com/page/temesta-expidet-injection-pfizer-1301601",
 "pmc_scurvy_gandhi_2023": "EPMC:PMC10296835",
 "pmc_rickets_baroncelli_2024": "EPMC:PMC11066174",
 "pmc_s2k_pruritus_2025": "EPMC:PMC12529596",
 "efient_fi_ch": "https://arzneimittelinfo.ch/efient-221631/fachinformation",
}
def txt_from_html(raw):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", raw); h = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</tr>|</h\d>|</div>|</sec>|</title>", "\n", h)
    t = H.unescape(re.sub(r"<[^>]+>", " ", h)); t = re.sub(r"[ \t]+", " ", t); return re.sub(r"\n\s*\n+", "\n", t)
def get(name, url):
    out = os.path.join(D, name + ".txt")
    if os.path.exists(out): return "déjà là"
    real = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{url[5:]}/fullTextXML" if url.startswith("EPMC:") else url
    raw = os.path.join(D, name + ".raw")
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0 (X11; Linux x86_64)", "--max-time", "90", real, "-o", raw], check=False)
    mt = subprocess.run(["file", "-b", "--mime-type", raw], capture_output=True, text=True).stdout.strip()
    if mt == "application/pdf": body = subprocess.run(["pdftotext", "-layout", raw, "-"], capture_output=True, text=True).stdout
    else: body = txt_from_html(open(raw, encoding="utf-8", errors="ignore").read())
    os.remove(raw)
    src = ("https://pmc.ncbi.nlm.nih.gov/articles/" + url[5:] + "/") if url.startswith("EPMC:") else url
    open(out, "w", encoding="utf-8").write(f"SOURCE: {src}\nRELEVÉ: {datetime.datetime.now():%Y-%m-%d %H:%M} CET\n\n" + body)
    return f"{len(body)} car."
if __name__ == "__main__":
    for n, u in URLS.items(): print(n, get(n, u))
