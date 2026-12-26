---
title: "TFS2018 to AzureDevops 2019 Upgrade -Part 3"
date: 2020-01-17 16:02:05 +0000
categories:
  - "Azure Devops"
tags:
  - "azure devops 2019"
  - "azure devops upgrade guide"
image: /assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part1image0-2.png
---

## Table of Contents

[TFS2018 to AzureDevops 2019 Upgrade Part 1: Approach](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-1/)

[TFS2018 to AzureDevops 2019 Upgrade Part 2: Create TFS Sandbox](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-2/)

TFS2018 to AzureDevops 2019 Upgrade Part 3: Upgrade sandbox instance to Azure Devops 2019 (this article)

[TFS2018 to AzureDevops 2019 Upgrade Part 4 Upgrade production instance to Azure Devops 2019](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-4/)

In Part 1, I outlined the approach I had in mind to upgrade our TFS infrastructure. In Part 2, I narrated the steps to create a sandbox TFS instance. In this part, I will demonstrate the steps that were taken to upgrade that instance by installing AzureDevops2019. As of writing the URL for the installer is available at [https://azure.microsoft.com/en-us/services/devops/server/](https://azure.microsoft.com/en-us/services/devops/server/)

<!--more-->

![AzureDevopsUpgrade-Part3Image0](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image0.png){: width="492" }

*Note: Prior to installation, I ensured with help from Data Center Operations that there was no way sandbox TFS instance (application and database tier) was able to communicate with production TFS instance. Moreover before the installation, I requested Data Center Operations to take a snapshot of the application and database tier virtual machines. The snapshots become handy if I have to revert and re-try the installation. I would strongly advocate taking a snapshot before proceeding with an important upgrade like Azure Devops.*

![AzureDevopsUpgrade-Part3Image1](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image1.png){: width="462" }

Azure Devops 2019 installation took 35 minutes on sandbox instance.

After successful installation the application tier had to be restarted.

![AzureDevopsUpgrade-Part3Image2](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image2.png){: width="462" }

Following the restart, the below portal opened to configure Azure Devops (no more TFS!!)

![AzureDevopsUpgrade-Part3Image3](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image3.png){: width="924" }

I selected the second option (image below) since this was not a fresh installation but an upgrade to the existing TFS instance.

![AzureDevopsUpgrade-Part3Image4](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image4.png){: width="919" }

On the databases tab I did not select anything other than confirming that I had a backup... rest of the values were picked up by the configuration wizard.

![AzureDevopsUpgrade-Part3Image5](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image5.png){: width="922" }

On the deployment scenario confirmation tab I went ahead with Production Upgrade since this was a sandbox environment which didn't interfere with production TFS instance. (*I would select that option while upgrading production TFS instance as well*)

![AzureDevopsUpgrade-Part3Image6](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image6.png){: width="922" }

Confirmed the login credentials for the service account for AzureDevops

![AzureDevopsUpgrade-Part3Image7](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image7.png){: width="923" }

Followed by configuring the application tier

![AzureDevopsUpgrade-Part3Image8](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image8.png){: width="922" }

**Search option was disabled** so there was nothing to do there. This was because Search was not installed in the previous version (TFS2018.Update2). This can however be configured after the rest of the application is configured and upgraded.

![AzureDevopsUpgrade-Part3Image9](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image9.png){: width="921" }

**Same for Reporting** and this too can be configured after the upgrade.

![AzureDevopsUpgrade-Part3Image10](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image10.png){: width="924" }

Once all the configuration settings had been updated, a confirmation page loaded up that listed all the values that were selected.

![AzureDevopsUpgrade-Part3Image11](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image11.png){: width="923" }

I verified that all was good and triggered a readiness check that ran for a couple of minutes.

![AzureDevopsUpgrade-Part3Image12](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image12.png){: width="924" }

All our XAML builds have been ported to task based build and release pipeline system a couple of years back and we were not using any XML builds. In case your team still is using, there is some helpful information provided here: [https://docs.microsoft.com/en-us/azure/devops/pipelines/build/migrate-from-xaml-builds?view=azure-devops](https://docs.microsoft.com/en-us/azure/devops/pipelines/build/migrate-from-xaml-builds?view=azure-devops)

I acknowledged the warning and proceeded to Configure.

![AzureDevopsUpgrade-Part3Image13-a](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image13-a.png){: width="1416" }

It took about 13 minutes to configure and another 13 minutes to upgrade for a database of size 1.7TB.

![AzureDevopsUpgrade-Part3Image16-a](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image16-a.png){: width="993" }

![AzureDevopsUpgrade-Part3Image18](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image18.png){: width="924" }

… and got the console view I was waiting for.

![AzureDevopsUpgrade-Part3Image19](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-3/azuredevopsupgrade-part3image19.png){: width="986" }

The super-awesome Azure Devops Server Administration Console.

Notes:

It took less than 75 minutes to install, configure and upgrade the instance; way lower than what my previous few experiences have been working with TFS2010, TFS 2012, TFS 2015 and 2017 -if I remember right.
