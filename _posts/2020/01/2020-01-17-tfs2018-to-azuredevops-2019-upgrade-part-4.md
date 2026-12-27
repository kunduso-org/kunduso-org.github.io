---
title: "TFS2018 to AzureDevops 2019 Upgrade -Part 4"
date: 2020-01-17 16:03:31 +0000
categories:
  - "Azure Devops"
tags:
  - "azure devops 2019"
  - "azure devops upgrade guide"
image: /assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/azuredevopsupgrade-part1image0-2.png
---

## Table of Contents

[TFS2018 to AzureDevops 2019 Upgrade Part 1: Approach](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-1/)

[TFS2018 to AzureDevops 2019 Upgrade Part 2: Create TFS Sandbox](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-2/)

[TFS2018 to AzureDevops 2019 Upgrade Part 3: Upgrade sandbox instance to Azure Devops 2019](/2020/01/17/tfs2018-to-azuredevops-2019-upgrade-part-3/)

TFS2018 to AzureDevops 2019 Upgrade Part 4 Upgrade production instance to Azure Devops 2019 (this article)

<!--more-->

![AD-U-Image0](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image0.png){: width="233" }

*Updated as of March 8th 2020*

In the last three posts I mentioned about the series of steps that were taken to standup a parallel independent AzureDevops instance for the project teams to try their hands on. The project teams were requested to test out the new UI and familiarize themselves so that once the production instance was updated there was minimal learning curve. In the course of testing the new AzureDevops instances, a few fixes/upgrades were identified in order for the teams to be able to function efficiently. These were then classified into two categories – (i) fixes that can be implemented on current TFS instance that will carry into Azure Devops and (ii) fixes that need to be applied only after the upgrade.

For example changing a build logic could be done prior to upgrade while changing support for certain activities require the new features to be available before they can be applied.

Once all the fixes were in place, it was decided to upgrade to Azure Devops 2019 Update 1 (instead of Azure Devops 2019).

On the day the upgrade was being carried out, all project teams were requested to check-in/shelve their code changes, save their task groups, build definitions, work items, boards views, queries etc. and preferably close visual studio client on their machines.

Closer to the upgrade time, I logged into the database server and queried active connections from the tbl\_command table and reminded people to log off and close connection.

### Step 1

I then stopped all build agents so that no last minute checkin could trigger a build. This was to ensure that there is as less talking while the tool goes down.

go to this url for that: [http://${TFS-URL}/DefaultCollection/ed/\_admin/\_AgentQueue](http://${TFS-URL}/DefaultCollection/ed/_admin/_AgentQueue)

![AD-U-Image1](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image1.png){: width="653" }

### Step 2: Triggered TfsServiceControl quiesce

This command was triggered on the application server were TFS was installed. This took approximately 6-7 minutes. I verified that the service was turned off by trying to access the TFS homepage which returned a service not available page.

![AD-U-Image2](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image2.png){: width="646" }

### Step 3: Shutdown application and database server

This step was to prepare for a contingent and is not a mandatory step for Azure Devops upgrade. After the shutdown, a snapshot of both the servers were taken so that, if during the upgrade due to some unforeseen issued we had to bail out, we could just restore the snapshots and revisit the upgrade later. After the snapshots were taken, both the servers were powered back up.

### Step 4: Install Azure Devops 2019 update 1

![AD-U-Image3](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image3.png){: width="461" }

The installation took about 30 mins or so after which I was required to restart the application server.

![AD-U-Image4](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image4.png){: width="461" }

### Step 5: After the server was restarted, when I logged in, I got the below Configuration Center window ready

![AD-U-Image5](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image5.png){: width="894" }

### Step 6: Click on Start Wizard

![AD-U-Image6](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image6.png){: width="922" }

Since this was an updated to an existing instance (TFS2018.Update2) I selected the options that I have existing databases. Click Next.

### Step 7: Specify Configuration database

![AD-U-Image7](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image7.png){: width="920" }

This value was picked up from the existing setup.

### Step 8: Deployment scenario:

![AD-U-Image8](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image8.png){: width="923" }

This being a production upgrade, I selected the default option.

### Step 9: Provide service account under which Azure Devops will run

![AD-U-Image9](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image9.png){: width="920" }

### Step 10: Verify the application url and SSH Settings

![AD-U-Image10](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image10.png){: width="922" }

### Step 11: Configure search

![AD-U-Image11](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image11.png){: width="922" }

### Step 12: After selected all appropriate configuration values, I got to the review page

![AD-U-Image12](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image12.png){: width="922" }

### Step 13

I reviewed all and it looked good. Clicked Verify which started readiness check.

![AD-U-Image13](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image13.png){: width="917" }

### Step 14: After the readiness check completed a confirmation was requested

![AD-U-Image14](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image14.png){: width="916" }

Since we had already migrated all our builds, I selected the checkbox (which enabled the Configure button) and proceeded.

![AD-U-Image15](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image15.png){: width="914" }

It took about 10 mins to configure

![AD-U-Image16](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image16.png){: width="917" }

### Step 15: I clicked on Next and the upgrade was already in progress

![AD-U-Image17](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image17-1.png){: width="917" }

The upgrade step took a little less than 18 minutes and when I clicked Next, I got the Success page! Azure Devops upgrade done.

![AD-U-Image19](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image19.png){: width="918" }

Clicked on Close.

I verified that the product version was correct and then reviewed the other configuration values.

![AD-U-Image20](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image20.png){: width="980" }

![AD-U-Image21](/assets/images/2020/01/tfs2018-to-azuredevops-2019-upgrade-part-4/ad-u-image21.png){: width="1155" }

### Step 16: I enabled all the build agents (that were disabled prior to the upgrade) and then started my smoke test to ensure that all the features and functionalities are working as expected

## Conclusion

The upgrade process took close to 2 hours which isn’t bad at all considering our 1.7 TB database size. Practicing the upgrade on sandbox instance was a confidence booster. Also having project teams try out the sandbox instance ensured that there was just one issue reported post the upgrade.

## Notes

The application and database server snapshots were deleted once all project teams were comfortable with the upgrade.

Azure Devops build definitions were working fine with build agents that were configured on TFS 2018
