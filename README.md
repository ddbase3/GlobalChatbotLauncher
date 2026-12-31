# GlobalChatbotLauncher

The single BASE3 global chatbot window implementation for ILIAS, WordPress,
Moodle and other hosts. This is an ES module. Do not copy or fork its JavaScript
or CSS into host integrations.

Source: `src/`; published files: `ClientStack/assets/globalchatbotlauncher/`.
Run `../../deploy-global-chatbot-launcher.sh` after editing the source. The
published tree is an exact copy of the source tree.

Embed a hidden element with `data-base3-global-chatbot-launcher`, the render URL,
configuration identity and translated labels. Then load
`index.js` as a module and the CSS using the host's `IAssetResolver`.

The host alone decides visibility and builds its own BASE3 chatbot render URL.
The module does not interact with authorization, chatbot services or storage
other than browser session/local storage for window state, preferences and dimensions.
All five modes remain selectable. The six preferences default to enabled and are
editable in the mode dropdown under a personal preferences section. The section
starts collapsed each time the dropdown opens; expansion is not persisted.
The browser stores the six preferences under the existing
identity prefix plus `:preferences`. No SettingsStore data is consulted.
The module imports the shared ModularDropdown public asset alongside the launcher;
serve both sibling directories and run the tests against the deployed assets.

When a window mode enables resizing, the resize grip supports both pointer dragging
and keyboard arrow keys. Hold Shift for larger keyboard increments.

The host may supply formatted branding through `data-header-title`. Only
`strong`, `b`, `em`, `i` and `br` are inserted into the live title element;
all attributes are removed, and scripts/styles are discarded.

The rendered chatbot section fills the available panel body height in all modes.
The scope is limited to the launcher's direct chatbot child; ordinary host embeds
keep their own height.

## Docked host headers

A host may supply `data-dock-header-target` for a fixed header that must end
at the sidebar edge. `GlobalChatbotLauncher` adjusts that header's inline width
and right offset on desktop when the sidebar opens or resizes, and restores
the previous inline values when the sidebar closes. WordPress supplies
`#wpadminbar` through this existing host option. The sidebar's stacking level
is higher than the standard WordPress administration bar, so the panel stays
visible even if the host header does not resize (for example on narrow screens).
The shared CSS does not hide or alter host toolbars globally.

## Body scrollport docking

For hosts using `data-dock-target="body"`, docked mode transfers vertical
scrolling from the viewport to the reduced-width page body, placing the page
scrollbar at the sidebar boundary. The original document scroll position and
inline layout styles are restored on close or mode change. Host-specific
footer layout rules remain with the host. Other dock targets retain their
existing resizing behavior.

## Regression tests

Run `npm test` and `python3 tests/preferences-browser-test.py` from this directory
after deploying both libraries. The Chromium test uses real DOM, CSS and input
interactions with fixture fetch/storage and a stubbed fullscreen request; actual
host navigation, browser fullscreen and native host layout need integration tests.
