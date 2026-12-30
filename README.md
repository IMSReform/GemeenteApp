# Gemeente-app

App van de Gemeente van Zevende Dags Adventisten, Reformatiebeweging.

## Online zetten
1. Voeg deze map in GitHub Desktop toe als nieuwe repository.
2. Zet op github.com bij Settings, Pages de branch `main` aan.

## Berichten en agenda bijwerken
Open in de app Instellingen, Beheer. Koppel daar eenmalig de repository met een fine-grained token (alleen deze repository, Contents: Read and write). Daarna publiceer je met één knop.
Alles staat in `content/gemeente.js`. Dat bestand is openbaar. Verjaardagen en namen tussen `[[` en `]]` worden bij het publiceren versleuteld met de gemeentecode. Al het andere is voor iedereen te lezen. Pas dit bestand daarom aan via Beheer in de app en niet met de hand.

## Video's
De afspeellijsten komen rechtstreeks van YouTube. De lijst "Video's van deze week" wordt om de paar uur bijgewerkt door GitHub (`.github/workflows/videos.yml`). Zet daarvoor in de repository bij Actions de workflows aan als GitHub daarom vraagt. Klik in GitHub Desktop op Pull origin voordat je zelf iets verstuurt.

## Mappen
- `index.html`: de app
- `content/`: berichten, agenda en foto's
- `data/`: Sabbatschoolles, EGW-boeken, kruisreferenties, zangboek en lettertypen
