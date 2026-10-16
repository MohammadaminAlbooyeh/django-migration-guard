# Release checklist

## One-time setup
1. Create a release keystore (keep it out of git):
   `keytool -genkeypair -v -keystore release.jks -alias multafacile -keyalg RSA -keysize 2048 -validity 10000`
2. Copy `keystore.properties.example` to `keystore.properties` and fill in the passwords.
   Alternatively export `KEYSTORE_FILE`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD` as environment variables.
3. Put the real AdMob IDs in `~/.gradle/gradle.properties` (never in the repo):
   `ADMOB_APP_ID=ca-app-pub-...~...` and `ADMOB_BANNER_UNIT_ID=ca-app-pub-.../...`
4. For CI releases, add these GitHub secrets: `KEYSTORE_BASE64` (`base64 -i release.jks`),
   `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`, `ADMOB_APP_ID`, `ADMOB_BANNER_UNIT_ID`.

## Every release
1. Bump the version: `-PVERSION_CODE=<n> -PVERSION_NAME=<x.y.z>` (or edit the defaults in `app/build.gradle.kts`).
2. Build the bundle: `./gradlew bundleRelease` -> `app/build/outputs/bundle/release/app-release.aab`.
   On CI, push a tag `v*` and download the `app-release` artifact from the workflow run.
3. Verify the bundle is signed with the release key and uses the real AdMob IDs.
4. Upload to Play Console (internal testing first), fill in `docs/play-listing.md` content and `PRIVACY_POLICY.md` URL.
5. Complete the Play data-safety form (ads SDK, billing, no account data).
6. Tag the commit: `git tag v<x.y.z> && git push --tags`.
