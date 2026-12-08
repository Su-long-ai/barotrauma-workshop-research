# Support-version aggregation fix

Run 47986162207 proved target generation and all five audit shards were healthy, but aggregate failed with NameError because support-binding state variables were referenced in the summary row before being initialized.

This commit initializes binding, validated root version, actual root version, and support version state inside the per-record merge loop before row construction. No gate semantics are changed.
