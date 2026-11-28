# Apple Sign-In for Unity

[![Package validation and release](https://github.com/coolishbee/apple-signin-unity/actions/workflows/release.yml/badge.svg?branch=main)](https://github.com/coolishbee/apple-signin-unity/actions/workflows/release.yml)

Sign in with Apple on iOS, Android, the Unity Editor, and Windows/macOS/Linux
standalone players. Your game server validates credentials and manages sessions.

See the [package documentation](Packages/com.coolishbee.apple-signin/README.md)
for installation, API usage, platform setup, samples, and the redirect-server contract.

Requires Unity 2022.3 or later. Open `SampleProject/` with Unity 6000.3.18f1.
The repository root is not a Unity project. The distributable package lives in
`Packages/com.coolishbee.apple-signin/`.

## Development and releases

Documentation, comments, and contributor-facing text use English. Keep the packaged
sample and the copy in `SampleProject/Assets/SignInSample/` synchronized, preserving
Unity asset GUIDs when moving files.

See [release instructions](.github/RELEASING.md) for local validation, version tags,
OpenUPM registration, and publishing retries.

## License

[MIT](Packages/com.coolishbee.apple-signin/LICENSE). AppleAuth and Unity External
Dependency Manager are separate dependencies with their own licenses.
