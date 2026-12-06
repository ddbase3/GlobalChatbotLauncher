# Privacy

The global launcher uses origin-local browser storage for its six boolean presentation
preferences, last mode and window dimensions and tab-local session storage for open
overlay/sidebar restoration. Keys include the chatbot group/name, not account IDs.
The preferences section is collapsed whenever the menu opens; its expansion state
is transient and not stored. Shared browser profiles share preferences. No automatic
expiry is implemented. Users
can delete these values in browser settings; disabling remembering/resizing removes
the corresponding saved value and disabling reopening clears the session marker.
The launcher does not transmit these preferences or store chatbot messages. It fetches
chatbot markup from the host-provided render URL using same-origin credentials. The
host independently authorizes that request and determines backend data processing,
retention, recipients and transfers. No legal compliance claim is made; the deployment
must assess terminal-storage consent and privacy obligations.
