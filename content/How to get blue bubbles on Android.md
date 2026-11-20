# How to get blue bubbles on Android
#publish 
_Part of a series on [[My tech setups]]._

## TL;DR
I get iMessage on my Pixel phone by running OpenBubbles while keeping a jailbroken iPhone 7 online at home as a certificate relay server. You can also send/receive FaceTimes this way!

## How it works
The relay server never sees any messages. All it does is periodically send cryptographic proofs of being a genuine iPhone to Apple's servers every ~24h or so, allowing Apple's servers to issue an iMessage certificate tied to my phone #. My iPhone then forwards that certificate to my Android, so that my Android may receive iMessages directly from Apple. It's E2E encrypted!

A handy diagram:
![[image_fe87fa52.jpg]]

NOTE: Jailbreaking your phone is optional, but it lets me run the relay server without keeping the screen unlocked 24/7. Up to you but I recommend it.

## What I did
1) Buy a cheap iPhone.
    - The best options are specifically the iPhone {6s, 6s Plus, 7, 7 Plus, or SE 1st gen 2016}, because these phone models cannot update beyond iOS 15.8, the last version of iOS capable of sideloading Trollstore without necessarily jailbreaking.
    - They're also cheap; mine was $35 used on eBay.
2) Follow the steps on https://openbubbles.app/docs/pnr.html to sideload Trollstore and install ValidationRelay.
    - IMPORTANT: ValidationRelay is **broken** as of November 2026. You should install [ValidationRelay+](https://github.com/mkitchingh/ValidationRelay-plus) instead, which is a fork of the original code with a fix for Apple's October 2026 identity patch.
        - This fork is safe from malware according to my Claude Opus 5.5 on [[2026-11-19]].
3) Use Trollstore to install [Dopamine](https://ellekit.space/dopamine/).
4) Jailbreak the iPhone using Dopamine.
5) Download ChargeLimiter and Immortalize from the jailbroken store, Sileo.
    - ChargeLimiter --> prevents the battery from degrading so quickly. I set my battery to charge when >=50% full and stop charging at <=60%.
    - Immortalize --> runs the relay server even when the phone screen is off.
6) On your Android phone, download OpenBubbles from the Play Store. Do the onboarding steps.
7) Back on the iPhone, open ValidationRelay and give your registration code to the Android app.
8) Done!!

### Post-setup, to make sure Immortalize is working
1) Long press the ValidationRelay app --> toggle on Immortalize. This should keep the app foregrounded even when the screen locks.
2) Lock the iPhone screen.
3) Wait ~24 hours until OpenBubbles requests a new iMessage certificate from the relay server (you can see exactly when this will happen by going to your Android device, OpenBubbles > Settings > Renewal).
4) Check OpenBubbles to see if there was an issue. If not, you should be good!