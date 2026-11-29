# Eine App einreichen

App-Beiträge werden als Pull Request entgegengenommen. Eine Aufnahme setzt voraus, dass die App quelloffen ist und die Metadaten auf das offizielle Projekt verweisen.

## Voraussetzungen

- Ein öffentliches GitHub-Repository mit Versions-Tags.
- Ein GitHub-Release pro Version mit genau einer universellen APK.
- Eine stabile Android-Paket-ID sowie Versionsname und Versionscode.
- Optional Fastlane-Metadaten im Quellcode-Repository für Beschreibung, Übersetzungen und Grafiken.

Das Release-Tag muss dem konfigurierten Muster entsprechen, zum Beispiel `v1.2.3`. Der APK-Dateiname muss zum Eintrag in `apk_pattern` passen. Mehrere APKs und ABI-Splits werden derzeit nicht unterstützt.

## Änderungen im Pull Request

Füge diese beiden Einträge hinzu:

1. `metadata/<applicationId>.yml` mit App-Informationen und Versionsprüfung.
2. Einen Eintrag für die App in `config/apps.json`.

Eine APK muss nicht in den Pull Request aufgenommen werden. Nach dem Merge lädt das Repository die aktuelle APK aus dem Upstream-Release.

Die Metadatei sollte App-ID, Kategorien, Lizenz, Kurz- und Langbeschreibung, Upstream-Links und Version enthalten. Für automatische Updates werden außerdem `RepoType`, `Repo`, `UpdateCheckMode` und `UpdateCheckData` benötigt. `Repo` muss auf das Git-Repository des Projekts zeigen. Die Versionsprüfung muss Versionsname und Versionscode aus Tags oder Quelldateien ermitteln können.

Der App-Eintrag in `config/apps.json` enthält:

- `appid`: Android-Paket-ID.
- `repository`: GitHub-Projekt als `konto/projekt`.
- `release_tag`: Release-Tag mit `{version}` als Platzhalter, zum Beispiel `v{version}`.
- `apk_pattern`: Dateimuster, das genau eine universelle APK auswählt.
- `fastlane_path`: Pfad zu `metadata/android` im Upstream-Projekt.

## Fastlane-Metadaten

Die Listings werden je Sprache aus `<fastlane_path>/<locale>/` übernommen. Unterstützt werden:

- `title.txt`
- `short_description.txt`
- `full_description.txt`
- `images/icon.png`
- `images/phoneScreenshots/*`

Weitere von Fastlane unterstützte Grafikordner können ebenfalls übernommen werden. Ohne Fastlane-Dateien können Texte in der App-Metadatei angegeben werden; Grafiken und Übersetzungen sind dann nicht verfügbar.

## Prüfung und Veröffentlichung

GitHub Actions prüft die Metadaten des Pull Requests. Nach Review und Merge werden Listing und APK synchronisiert und das Repository aktualisiert. Die APK wird unverändert mit der Signatur des App-Entwicklers veröffentlicht; sie wird hier weder gebaut noch neu signiert.
