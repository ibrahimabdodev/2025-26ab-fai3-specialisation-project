# Questions – IT – SQL Login Issue  
**Date:** 07/10/2025  

**10:08 – Nils Vos:**  
Hi Adriaan, BUAS02 and BUAS03 can’t log in to the SQL environment.  
Error message: “Cannot open database requested by the login.”  

**10:21 – Adriaan Verrest:**  
Checked the SQL server. Rights were not applied to all instances.  
I’ve re-added permissions for BUAS02 and BUAS03.

**10:34 – Nils Vos:**  
Still seeing the same issue, could it be Citrix related?

**10:42 – Adriaan Verrest:**  
Possible. I’ll restart the Citrix services and reassign roles.

**11:06 – Nils Vos:**  
It’s fixed. Both users can access again. Thanks!
