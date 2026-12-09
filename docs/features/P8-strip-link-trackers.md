# P8 — Strip trackers from links

Status: **implemented on iOS and Android** (iOS `474040c959`, Android `4bc3e3d5cc` in the `astra-signal-*` branches).

Verification: unit tests pass on both platforms (iOS — `AstraLinkTrackersTest`, 4 tests / 16 vectors; Android — `AstraLinkTrackersTest` 16 + `AstraLinkTrackersListTest` 1, plus new cases in `PrivacySettingsViewModelTest` and `PrivacySettingsScreenTest`). Manual UI verification (tapping a link in a chat, the toggle) was **not performed**: the chat and settings screens are available only after registration, and there is no test account yet.

Note on the license header: new files start with `Copyright 2026 AstraSignal` and `SPDX-License-Identifier: AGPL-3.0-only`. The Signal-iOS script `Scripts/lint/lint-license-headers` expects `Signal Messenger, LLC` and will flag such files; this is deliberate — the code was not written by Signal.
Source in AstraGram: `submodules/TelegramCore/Sources/AstraGram/AstraLinkSafety.swift` (`removingTrackers`, the `trackers` list), applied in `submodules/TelegramUI/Sources/OpenUrl.swift:362, 393`. The `stripLinkTrackers` setting is **on** by default (`AstraGramSettings.swift:304`).

## Requirement (shared by both platforms)

When the user **opens** an external link from a message (tapping the link, "Open link" in the long-press menu, tapping a link preview), query parameters that only track the click are removed from it. The cleaned link is opened.

Not changed:
- the message text (for sender and recipient);
- what is copied and shared via the menu (as in AstraGram, only opening is cleaned);
- Signal service links (groups, `signal.me`, proxy, calls, stickers) — they are handled before external opening;
- link previews when sending (a separate task, see "Next").

Setting: "Remove trackers from links", "Privacy" section, **on** by default. Stored locally in the encrypted DB, not synced to the server or other devices.

## Cleaning rules

1. Only `http` and `https` (case-insensitive). Other schemes are unchanged.
2. Only the query string is considered (between the first `?` and the first `#`). Path, host, port, and fragment are not changed.
3. A parameter is removed if its name (after percent-decoding, case-insensitive):
   - starts with `utm_`;
   - is in the list: `fbclid, gclid, gclsrc, dclid, gbraid, wbraid, msclkid, yclid, ysclid, twclid, ttclid, igshid, igsh, mc_cid, mc_eid, _hsenc, _hsmi, mkt_tok, vero_id, oly_anon_id, oly_enc_id, s_cid, li_fat_id, _openstat, rb_clickid, wickedid, srsltid`;
   - equals `si`, and the host is `youtube.com`, `youtu.be`, `spotify.com`, or a subdomain of them.
4. The remaining parameters are kept in the original order and original encoding. If nothing is removed, the link is returned **unchanged** (byte for byte).
5. If all parameters are removed, the `?` is dropped. Empty segments (`&&`) are discarded on reassembly.

Difference from AstraGram (a fix): `si` is removed only on the hosts themselves and their subdomains (`host == d || host.endsWith("." + d)`); in AstraGram the `hasSuffix` check also matched `notyoutube.com`.

## Test vectors (identical for iOS and Android)

| # | Input | Expected |
|---|---|---|
| 1 | `https://example.com/a?utm_source=x&id=5` | `https://example.com/a?id=5` |
| 2 | `https://example.com/?fbclid=abc` | `https://example.com/` |
| 3 | `https://example.com/p?a=1&gclid=2&b=3#frag` | `https://example.com/p?a=1&b=3#frag` |
| 4 | `https://example.com/p?UTM_Medium=x` | `https://example.com/p` |
| 5 | `https://www.youtube.com/watch?v=abc&si=XYZ` | `https://www.youtube.com/watch?v=abc` |
| 6 | `https://example.com/?si=keep` | unchanged |
| 7 | `https://open.spotify.com/track/1?si=abc` | `https://open.spotify.com/track/1` |
| 8 | `https://example.com/?id=1` | unchanged |
| 9 | `mailto:a@b.c?utm_source=x` | unchanged |
| 10 | `https://example.com/?q=a%20b&utm_campaign=c` | `https://example.com/?q=a%20b` |
| 11 | `https://user@youtu.be:443/x?si=1` | `https://user@youtu.be:443/x` |
| 12 | `https://notyoutube.com/?si=1` | unchanged |
| 13 | `HTTPS://Example.com/?srsltid=1&x=2` | `HTTPS://Example.com/?x=2` |
| 14 | `https://example.com/?utm%5Fsource=x` | `https://example.com/` |
| 15 | `https://example.com/a?b=1&&utm_term=2` | `https://example.com/a?b=1` |
| 16 | `https://example.com/a#x?utm_source=1` | unchanged (`?` inside the fragment) |

## Implementation

| | iOS | Android |
|---|---|---|
| Logic | `SignalServiceKit/AstraSignal/AstraLinkTrackers.swift` | `app/.../astra/AstraLinkTrackers.kt` |
| Setting | `SignalServiceKit/AstraSignal/AstraSettingsStore.swift` (`NewKeyValueStore`, collection `AstraSignalSettings`) | `app/.../keyvalue/AstraValues.kt` (`SignalStore.astra`) |
| Application | `ConversationViewController.handleUrl` (tap, long press → "Open", preview), `LongTextViewController`, `MessageDetailViewController.didTapLinkPreview` | `ConversationFragment.openLink` (tap, preview), fallback path `InterceptableLongClickCopyLinkSpan.onClick` |
| Toggle | `PrivacySettingsViewController`, "AstraSignal" section | `PrivacySettingsScreen` (feature:app-settings) |
| Tests | `SignalServiceKitTests/AstraSignal/AstraLinkTrackersTest.swift` | `app/src/test/.../astra/AstraLinkTrackersTest.kt` |

## Next (not part of P8)

- Cleaning links in outgoing text before sending (changes what the other party sees → a separate setting, off by default).
- Cleaning the URL before requesting a link preview when sending.
- P7 — dangerous link warning (the second half of `AstraLinkSafety`).
