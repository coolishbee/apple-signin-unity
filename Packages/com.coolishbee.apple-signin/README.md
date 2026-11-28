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
unity test ./SampleProject --mode EditMode --output /tmp/apple-signin-editmode.xml
```

The package and sample-project copies of the example must stay synchronized.

## License

[MIT](LICENSE). AppleAuth and Unity External Dependency Manager retain their own licenses.

## Redirect-server contract (version 1)

The redirect server is not included. Browser sign-in requires your HTTPS server
and an Apple Services ID with the server domain and return URL registered.

### Android authorization and return

The client opens Apple's authorization endpoint with `client_id`, HTTPS
`redirect_uri`, `response_type=code id_token`, `response_mode=form_post`, `state`,
and, by default, `nonce`. No name or email scope is requested.

The state is UTF-8 JSON encoded as unpadded Base64URL:

```json
{"version":1,"applicationId":"com.example.game","random":"a fresh 32-character GUID"}
```

`applicationId` is `Application.identifier`, matching the installed Android
package name. The client keeps the entire encoded state for exact comparison.
The nonce is a separate cryptographically random value; it is sent to Apple and
compared against the token claim without SHA-256 transformation.

The server must:

1. Validate the state size, format, version, and application ID against an allowlist.
2. Preserve the original state on both success and error responses.
3. Return a `303` redirect with this Location:

   ```text
   intent://callback?<query>#Intent;package={applicationId};scheme=signinwithapple;end
   ```

4. Include each available `state`, `id_token`, `code`, and `error` query field
   once, using standard URI encoding. The `user` field is unnecessary.
5. Set `Cache-Control: no-store`. Never log tokens, authorization codes, or callback URLs.
6. If supporting legacy GUID-only states, keep their existing route separate
   from the version 1 protocol.

Do not redirect malformed or missing state to an arbitrary app. End with a server
error; the client will cancel on return or time out. The Android manifest registers
`signinwithapple://callback`; the intent's `package` selects the intended app.

### Editor and desktop login page

The state additionally contains the temporary loopback listener port:

```json
{"version":1,"applicationId":"com.example.game","random":"a fresh 32-character GUID","port":51234}
```

The client opens a sibling `apple-auth-login` page beside `RedirectUri`:

```text
GET https://example.com/apple-auth-login?client_id=...&state=...&nonce=...
```

The server must:

1. Validate state as above and require a port between 1024 and 65535.
2. Serve HTML with `Cache-Control: no-store`, escaping all injected HTML/JavaScript values.
3. Load Apple's JavaScript SDK and start authorization from a user gesture to avoid
   popup blocking:

   ```html
   <script src="https://appleid.cdn-apple.com/appleauth/static/jsapi/appleid/1/en_US/appleid.auth.js"></script>
   ```

   ```javascript
   AppleID.auth.init({
     clientId,
     scope: '',
     redirectURI,
     state,
     nonce,
     usePopup: true
   });
   AppleID.auth.signIn();
   ```

4. On success, forward the authorization `state`, `id_token`, and `code`; on failure,
   forward the original `state` and `error`, such as `user_cancelled_authorize` or
   `popup_closed_by_user`. Navigate to `http://127.0.0.1:{port}/callback` with the
   same query encoding rules used for Android.

The client accepts only loopback `GET /callback` requests, replies with a completion
page, and closes the listener. Closing the entire browser tab or browser cannot
be detected and therefore waits for the timeout. Stopping Editor Play Mode or
reloading scripts completes a pending request as canceled.

### Optional nonce

`AppleSignInConfiguration.UseNonce` defaults to `true`. Set it to `false` only
when integrating with a server that rejects identity tokens containing a nonce.
When disabled, all platforms omit the nonce, browser URLs omit its parameter,
and token parsing skips nonce validation. The login page must also omit `nonce`
from `AppleID.auth.init` when the query has no nonce.

### Verification and request lifetime

The client checks the callback URI, state, nonce, and token `sub`/`aud` fields.
Your game server must verify the JWT signature, issuer, audience, and expiration
before establishing an authenticated session. Client parsing alone is insufficient.
Loopback query URLs may reach browser history, and another local process may
race for the port. Custom schemes are shared across apps; browsers that ignore
an intent's package restriction may offer another app as a handler.

Requests live only in memory and are not restored after process termination.
On Android, returning after leaving the app without a result cancels after a
500 ms grace period, including returns through the home screen. Late callbacks
for completed requests are ignored. Canceling or timing out does not forcibly
close the browser. On iOS, canceling the wait does not allow another request
until the outstanding native authorization finishes.

Test actual account sign-in, callback errors and duplicates, back/home navigation,
browser fallback, and process termination on devices with your server. Synthetic
callbacks and EditMode tests do not verify real Apple authentication.
