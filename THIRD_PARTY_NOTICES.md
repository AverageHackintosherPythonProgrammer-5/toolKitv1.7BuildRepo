# Third-party notices

## Python dependencies

The Python port currently declares no third-party runtime Python dependencies. It uses the Python standard library. Packaging/build requirements are `setuptools` and `wheel`.

## Microsoft Windows tools

Depending on the operation, the toolkit invokes Windows components such as DISM, PnPUtil, Windows PowerShell, and Expand. These are not bundled in this repository and remain subject to their respective Microsoft terms.

ISO creation can use `oscdimg.exe` from the Microsoft Windows Assessment and Deployment Kit (Windows ADK). The setup manager may download the official Microsoft ADK setup program after the user opts in, verify its Authenticode signature, and request elevation to install the Deployment Tools component. The ADK installer and Oscdimg are not redistributed as part of this repository.

## Project license

The repository includes the GNU General Public License, version 3, in [LICENSE](LICENSE). This notice is informational and does not replace the license text or the terms accompanying any external software.
