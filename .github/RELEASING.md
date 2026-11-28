# Package validation and releases

The package is `com.coolishbee.apple-signin`. Its version is declared in
`Packages/com.coolishbee.apple-signin/package.json`; tags use `v<version>`.

## Local validation

Requires Python 3 and npm. From the repository root:

```sh
python3 .github/scripts/package_release.py validate
python3 -m unittest discover -s .github/scripts -p 'test_*.py'
unity test ./SampleProject --mode EditMode --output /tmp/apple-signin-editmode.xml
```

Close the sample project before running batch-mode tests. Validate Android builds
and iOS exports when changing platform bridges, namespaces, or build processors.
Unity 2022.3 is the declared minimum; the sample project uses 6000.3.18f1.
Do not claim a Unity version or device authentication flow was tested unless it was.

## Initial OpenUPM registration

1. Push the validated package and release workflow to the public repository's `main`
   branch. The workflow creates `v0.2.0` after validation. Publishing remains disabled
   until the repository variable `OPENUPM_ENABLED` is `true`.
2. Confirm Git URL installation using the version tag:

   ```text
   https://github.com/coolishbee/apple-signin-unity.git?path=Packages/com.coolishbee.apple-signin#v0.2.0
   ```

   Configure AppleAuth first with `openupm add com.lupidan.apple-signin-unity@1.5.0`.
3. Submit `.github/openupm.yml` as
   `data/packages/com.coolishbee.apple-signin.yml` to the OpenUPM repository using
   its [registration process](https://openupm.com/docs/adding-upm-package.html).
   Keeping the metadata here does not register the package.
4. After registration is accepted, set the GitHub repository Actions variable
   `OPENUPM_ENABLED` to `true` and manually run the release workflow with version `0.2.0`.
5. Confirm registry installation in a fresh Unity project:

   ```sh
   openupm add com.coolishbee.apple-signin@0.2.0 com.lupidan.apple-signin-unity@1.5.0
   ```

   Check dependency resolution, compilation, and sample import. Unity External
   Dependency Manager resolves from the Unity registry. The sample needs uGUI.

The publishing action uses GitHub OIDC with `id-token: write`; no registry token
is required. OpenUPM must already know this package and its public repository URL.

## Subsequent releases and retries

Update the package version and English changelog, validate, and push to `main`.
The workflow creates the new tag and, when enabled, waits for OpenUPM availability.
An existing version is skipped; tag contents are never replaced automatically.
For a failed or previously disabled publication, manually run the workflow with the
existing version. Historical retries require that the tag belongs to this branch's
history and its package name and version match.
