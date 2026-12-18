# Customization research sources

The catalog is an opt-in collection of Windows registry preferences and policy-backed settings. These sources are the primary documentation used to research the policy families; they are not a claim that every setting works identically on every edition/build.

## Microsoft Learn

- [Policy CSP – Settings](https://learn.microsoft.com/windows/client-management/mdm/policy-csp-settings) — AutoPlay and settings-related policies.
- [Policy CSP – Privacy](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-privacy) — app privacy permissions and related policy mappings.
- [Policy CSP – System](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-system) — diagnostics, OneDrive-related controls, System Restore and other system policy families.
- [Policy CSP – AutoPlay](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-autoplay) — AutoPlay policy behavior and registry mapping.
- [ADMX_WindowsExplorer Policy CSP](https://learn.microsoft.com/windows/client-management/mdm/policy-csp-admx-windowsexplorer) — Explorer policy mappings.
- [Understanding ADMX-backed policies](https://learn.microsoft.com/en-us/windows/client-management/understanding-admx-backed-policies) — how administrative-template settings map to policy registry values.
- [Enable ADMX policies in MDM](https://learn.microsoft.com/en-us/windows/client-management/enable-admx-backed-policies-in-mdm) — policy scope and supported configuration model.
- [Group Policy preferences](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-preferences) — distinction between policy and preference behavior.
- [System configuration tools in Windows](https://support.microsoft.com/en-us/windows/experience/system-configuration-tools-in-windows) — Microsoft's caution about registry editing.

## Windows 7 logon background

- [Lubby: Windows Vista/7 logon-screen background](https://www.lubby.org/en/DB/details/LKBEN10886) — JPEG size and OEMBackground guidance.
- [ProfAdmins: Windows 7 custom logon background](https://profadmins.com/2013/06/19/how-to-set-a-custom-logon-screen-background-on-windows-7/) — registry key and wallpaper location.

## Limitations

- Windows registry tweak lists on the internet often mix undocumented values, obsolete settings, conflicting values, and settings that apply only to one Windows release. We do not import every arbitrary tweak just to inflate the number.
- The catalog contains policy-backed entries and shell preferences, but it is not an exhaustive list of every Windows registry value.
- A registry value may be ignored by Windows if its policy is unsupported, overridden by Group Policy/MDM, or requires a different edition/build. Test on a disposable offline image and review the result before deployment.
- A few settings are intentionally restrictive. They are not selected by default; select only options you understand.
