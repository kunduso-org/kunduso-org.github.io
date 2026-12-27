---
title: "Getting started with Azure DevOps"
date: 2019-11-07 13:41:03 +0000
categories:
  - "Azure Devops"
tags: []
image: /assets/images/2019/11/getting-started-with-azure-devops/azuredevops-gettingstarted.png
---

I have been working on TFS (aka Azure DevOps now) since 2008. Earlier as an SCM-Build engineer and from 2013 as an admin as well. Back in the days, I used TFS as a source code repository, build automation, and work item management tool predominantly and later with the addition of release management as an automated deployment tool (not for long though). Those who were fortunate enough to have used TFS RM when it was newly released would remember how difficult it was to use it. However, the opportunity was promising. Long story short and with more and more open-source development tools making inroads, Microsoft also bit the bullet (maybe a little late, according to me) and now we have Azure DevOps. So one of these days I thought of taking a look around to see what does it have to offer.

![AD-GettingStarted-Image1](/assets/images/2019/11/getting-started-with-azure-devops/ad-gettingstarted-image1-1.png){: width="897" }

Start free? I mean, why not? All I needed was to log-in via my Microsoft account.

After logging in, I was prompted to create an organization. What is an organization? I googled around and read a couple of docs on that. Basically, it's your support system to build your software. You get:

-access to a board to track your work items, and sprint

-add a few people to your team if you want to (but not beyond 5 if you want it to be free),

-link to your code repository -TFVC or Git

-create build and release pipeline and such.

More details here and here.

[https://docs.microsoft.com/en-us/azure/devops/organizations/accounts/organization-management?view=azure-devops](https://docs.microsoft.com/en-us/azure/devops/organizations/accounts/organization-management?view=azure-devops)

[https://docs.microsoft.com/en-us/azure/devops/user-guide/plan-your-azure-devops-org-structure?view=azure-devops](https://docs.microsoft.com/en-us/azure/devops/user-guide/plan-your-azure-devops-org-structure?view=azure-devops)

If you are new to Azure DevOps, I think it is worth spending time and going through these links.

After the organization, it was time to create a project. You need a project to keep all your work together, right?

![AD-GettingStarted-Image2](/assets/images/2019/11/getting-started-with-azure-devops/ad-gettingstarted-image2.png){: width="643" }

The options are quite descriptive and I selected what made sense to me.... and my empty project was ready!

![AD-GettingStarted-WorkItem-Image1](/assets/images/2019/11/getting-started-with-azure-devops/ad-gettingstarted-workitem-image1.png){: width="825" }

As can be seen on the left, you get access to a pretty decent suite of products to get started. I've explored them in detail in the following subsequent posts.

[Part 2: Getting started with Azure DevOps -work items](/2019/12/24/getting-started-with-azure-devops-work-items/)

[Part 3: Getting started with Azure DevOps -add a repo](/2020/03/17/getting-started-with-azure-devops-add-a-repo/)

[Part 4: Getting started with Azure DevOps -create a build agent](/2020/02/19/getting-started-with-azure-devops-create-a-build-agent/)

[Part 5: Getting started with Azure DevOps -create a build pipeline -Part 1 (YAML pipeline)](/2020/05/15/getting-started-with-azure-devops-create-a-build-pipeline-part-1-yaml-pipeline/)

[Part 6: Getting started with Azure DevOps -create a build pipeline -Part 2 (Classic Editor)](/2020/05/15/getting-started-with-azure-devops-create-a-build-pipeline-part-2-classic-editor/)

[Part 7: Getting started with Azure DevOps -create a deployment group](/2019/12/27/azure-devops-deployment-groups/)

[Part 8: Getting started with Azure DevOps -create a release definition](/2020/05/22/getting-started-with-azure-devops-create-a-release-definition/)
