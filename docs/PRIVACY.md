# Privacy Policy: Social Media Agent

Last updated: 10 December 2026

"Social Media Agent" is a private tool operated by the owner of the Instagram and YouTube accounts
@gooddeeds_forothers, Qode (@qode.official) and Kumpaw (@kumpaw.official / @kumpaw.app). It is used only
to publish the owner's own content to the owner's own accounts. It is not offered to the public.

## Data accessed
- YouTube (Google): the OAuth scopes `youtube.upload` (to upload the owner's videos) and `youtube.readonly`
  (to confirm which channel a token belongs to). No other Google user data is requested.
- Instagram / Meta: publishing permissions for the owner's own business accounts.

## How data is used and stored
- Access and refresh tokens are stored as encrypted environment secrets of the owner's automation
  environment, never in this repository.
- The tool reads only the channel name and ID and the list of the owner's own recent posts, to avoid
  duplicate uploads. It does not collect, sell, or share personal data of viewers or any third party.
- Upload logs in this repository contain only public video IDs, titles and timestamps.

## Google API Services
Use of information received from Google APIs adheres to the
[Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy),
including the Limited Use requirements.

## Revoking access
Access can be revoked at any time at https://myaccount.google.com/permissions (Google) and in the
Instagram/Meta business settings.

## Contact
Via the repository owner on GitHub: https://github.com/deepsdog
