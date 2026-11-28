# Apple Sign-In for Unity

Sign in with Apple on iOS using AppleAuth, and on Android, the Unity Editor,
and Windows/macOS/Linux standalone players using a browser and your redirect server.
Requires Unity 2022.3 or later.

## Installation

First configure the AppleAuth registry dependency in your Unity project:

```sh
openupm add com.lupidan.apple-signin-unity@1.5.0
```

Then add this Git URL in Unity Package Manager:

```text
https://github.com/coolishbee/apple-signin-unity.git?path=Packages/com.coolishbee.apple-signin
```

Append `#<tag-or-commit>` to pin a revision. Unity External Dependency Manager
is declared as a package dependency and resolves from the Unity registry.

## Usage

```csharp
using Coolishbee.AppleSignIn;

// Required for Android, Editor, and desktop; unnecessary for native iOS sign-in.
AppleSignIn.Configuration = new AppleSignInConfiguration
{
    ClientId = "com.example.game.service",
    RedirectUri = "https://example.com/apple-auth-redirect"
};
var result = await AppleSignIn.DefaultInstance.SignInAsync(cancellationToken);
if (result.IsSuccess)
{
    // Send result.IdToken to your game server for verification. Never log tokens.
}
```

Call from Unity's main thread. The Editor requires Play Mode. No prefab,
manual Update call, or separate initialization is required. The first access to
`DefaultInstance` validates and copies the configuration; it cannot be replaced
later. Unsupported platforms throw `InvalidOperationException` on access.

## Results and cancellation

`Status` is `Success`, `Canceled`, or `Failed`. Successful results provide
`UserId`, `IdToken`, `Audience`, and an optional `AuthorizationCode`.
User cancellation returns `Canceled`; caller cancellation throws
`OperationCanceledException`. Concurrent requests return `AlreadyInProgress`.
`Timeout` defaults to 180 seconds and must be greater than zero and at most one hour.
The client does not create or restore a game-server session.

## Platform setup

- iOS: enable Sign in with Apple for your Apple Developer App ID and configure
  signing/provisioning. Build post-processing adds the capability, entitlements,
  and frameworks while preserving existing entitlements.
- Android: configure an Apple Services ID and registered HTTPS return URL.
  The bundled Java sources use Custom Tabs with browser fallback. Enable Custom
  Main Gradle Template, Custom Gradle Properties Template, and Custom Gradle
  Settings Template, then run Assets > External Dependency Manager > Android
  Resolver > Force Resolve. AndroidX Browser 1.5.0 is declared in
  `Editor/AppleSignInDependencies.xml`.
- Editor and desktop: configure the same Services ID and HTTPS redirect server.
  The server must provide an `apple-auth-login` page beside the redirect URL.
  Results return to a temporary loopback HTTP listener.
- WebGL and other unsupported platforms are unavailable.

If Google EDM4U is already installed, check other SDK dependencies before
switching with Assets > External Dependency Manager > Change To Unity's EDM.
Do not install both managers together. If an iOS export produces a CocoaPods
workspace, build `Unity-iPhone.xcworkspace`.

## Sample and development

Open `SampleProject/` with Unity 6000.3.18f1 and select
`Assets/SignInSample/Scenes/SampleScene.unity`. Configure Client Id and Redirect
Uri for browser platforms, then enter Play Mode or build with Unity's build UI.
The sample displays whether credentials were received, without exposing tokens.

Other projects can import SignIn Sample from Package Manager. The sample needs
a compatible `com.unity.ugui` package and uses legacy Text components.
The sample project already contains the example; do not import a second copy.

Run the EditMode suite using Unity Test Runner or, with the project closed:

```sh
unity test SampleProject --mode EditMode --output /tmp/apple-signin-editmode.xml
```

The package and sample-project copies of the example must stay synchronized.

## License

[MIT](LICENSE). AppleAuth and Unity External Dependency Manager retain their own licenses.
