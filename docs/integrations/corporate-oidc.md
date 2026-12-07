# Pilot connection for AD sign-in

Kamilya uses the customer's identity provider via OpenID Connect. Check
Microsoft Entra ID or an AD FS instance offering Authorization Code with
PKCE S256. An on-premises AD Domain Services installation alone does not
provide that browser protocol.

1. Register a confidential web application with `<Kamilya web origin>/login/corporate`
   as an exact redirect URI. The API can reach the token and JWKS endpoints,
   and test users can reach the authorization endpoint.
2. Obtain the exact issuer, client ID, authorization endpoint, token endpoint
   and JWKS URI from approved provider metadata. Load the client secret via
   the deployment's secret mechanism. Use separate applications, credentials
   and tenant/user mappings for each environment.
3. Populate the optional JSON secret `AUTH_CORPORATE_OIDC_CONFIG` with
   `issuer`, `authorization_endpoint`, `token_endpoint`, `jwks_uri`,
   `client_id`, `client_secret`, `tenant_id` and `subject_links`. For this
   pilot, `subject_links` is a small map from the exact pairwise `sub` received
   for this issuer and client application to an existing Kamilya student UUID.
   Obtain the subject through a controlled test registration, validate against
   the assigned test employee, and configure it independently of contact
   attributes. Only the deployment operator manages the mapping. Omit the
   setting to disable sign-in. With the setting absent, existing login
   methods remain available.
4. Select corporate sign-in in Kamilya. The browser returns to the same tab,
   completes the one-time request and receives the usual Kamilya session.
   The source account role and group claims grant no Kamilya permissions.
   Deactivation in Kamilya invalidates use of the local account. Confirm with
   the customer the separate policy for existing sessions when an account is
   disabled in AD alone. Provider-wide logout or revocation notifications
   are not part of this pilot.

Before enabling with real personnel, check sign-in and cancellation in the
target network, unlinked and inactive users, tenant isolation, refresh and
logout, time drift, key rotation, Valkey availability, and audit redaction.
Code and state must not appear in application analytics. Verify web access log
redaction for the callback path. Removing the configuration stops new corporate
sign-ins. Follow the normal local session-revocation procedure if existing
sessions also need to be revoked.

[Microsoft Entra ID OIDC](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc) ·
[AD FS OIDC flows and PKCE](https://learn.microsoft.com/en-us/windows-server/identity/ad-fs/overview/ad-fs-openid-connect-oauth-flows-scenarios)
