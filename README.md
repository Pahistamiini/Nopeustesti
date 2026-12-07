# Nopeustesti

Kevyt Windows-työpöytäsovellus verkkoyhteyden vasteajan (Ping) sekä lataus- ja lähetysnopeuden mittaamiseen.

## Ominaisuudet
- **Ping:** Mittaa yhteyden vasteajan millisekunteina (ms) TCP-yhteyden avulla
- **Download:** Mittaa latausnopeuden (Mbps)
- **Upload:** Mittaa lähetysnopeuden (Mbps)
- **Valmis `.exe`:** Toimii sellaisenaan Windowsissa ilman erillistä Python-asennusta

## Kehitys
Toteutettu Pythonilla ja CustomTkinterilla. Kehityksessä ja pakkaamisessa on käytetty AI-apua.

## Mittauspalvelin
Nopeusmittaus (Download ja Upload) käyttää Cloudflaren julkisia testipäätepisteitä. Tulokset heijastavat yhteyttä Cloudflaren verkkoon, joten ne voivat erota hieman esimerkiksi oman operaattorin tai muun palveluntarjoajan mittauspalvelimista.

## Käyttöohje (Windows `.exe`)
1. Siirry varaston oikean reunan **Releases**-osioon ja avaa uusin julkaisu (**Nopeustesti v1.0.0**).
2. Lataa liitetiedosto **`nettitesti.exe`**.
3. Käynnistä `nettitesti.exe` kaksoisklikkaamalla. (Jos Windows SmartScreen tai virustorjunta varoittaa tuntemattomasta julkaisijasta, voit valita *Lisätiedot / More info* → *Suorita joka tapauksessa / Run anyway*.)
4. Käynnistä mittaus sovelluksen käyttöliittymästä ja seuraa Ping-, Download- ja Upload-tuloksia.

## Ajo ja kääntäminen lähdekoodista (`nettitesti.py`)
Jos haluat ajaa tai kääntää sovelluksen itse Pythonilla:

```powershell
pip install customtkinter
python .\nettitesti.py
