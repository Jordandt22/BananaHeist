# Gun skins off sale

The three banana gun skins are out of the shop until version 5 ([[2026-12-27 262 Gun skins moved to version 5]]).

- **How:** `SELLS_GUN_SKINS` in `shared/Config/ShopConfig` is false, which leaves their whole slot out of the shop's list. Set it to true to sell them again; the code that paints the gun is still there.
- **Now:** no "Banana gun" tab, nobody can buy or put on a skin, and every gun has its normal look.
- **Saves are safe:** who already has a skin keeps it, also as the chosen one, but does not see it. The money is not given back. Checked with the test save: after a run without skins, the gold gun was still owned and chosen once they were switched on again.
- **Tested** alone on a computer: the shop opens with six tabs, asking the server for a skin gives nothing and costs nothing, the gun is plain. 53 shop checks pass, no script errors.
- **Not tested:** the six tabs on a phone; UI Builder looks at that.
- Not in a saved version yet: it goes along with UI Builder's next save.
