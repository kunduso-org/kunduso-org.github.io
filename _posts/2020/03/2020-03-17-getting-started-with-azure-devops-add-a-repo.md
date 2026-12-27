---
title: "Getting started with Azure Devops -add a repo"
date: 2020-03-17 12:00:11 +0000
categories:
  - "Azure Devops"
tags:
  - "azure repos"
  - "azuredevops"
image: /assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image0-3.png
---

This is **part 3 of a multipart series on getting started with Azure DevOps**. Please refer to the below links to access other notes in this series.

[Part 1: Getting started with Azure DevOps](/2019/11/07/getting-started-with-azure-devops/)

[Part 2: Getting started with Azure DevOps -work items](/2019/12/24/getting-started-with-azure-devops-work-items/)

Part 3: Getting started with Azure DevOps -add a repo (this note)

[Part 4: Getting started with Azure DevOps -create a build agent](/2020/02/19/getting-started-with-azure-devops-create-a-build-agent/)

[Part 5: Getting started with Azure DevOps -create a build pipeline -Part 1 (YAML pipeline)](/2020/05/15/getting-started-with-azure-devops-create-a-build-pipeline-part-1-yaml-pipeline/)

[Part 6: Getting started with Azure DevOps -create a build pipeline -Part 2 (Classic Editor)](/2020/05/15/getting-started-with-azure-devops-create-a-build-pipeline-part-2-classic-editor/)

[Part 7: Getting started with Azure DevOps -create a deployment group](/2019/12/27/azure-devops-deployment-groups/)

[Part 8: Getting started with Azure DevOps -create a release definition](/2020/05/22/getting-started-with-azure-devops-create-a-release-definition/)

There are three ways we can add code to our project in Azure DevOps. We could either **create a new repo, upload an existing local git repo, or import one.**

Whether to use TFVC or Git as a version control tool is determined when we create a project in our organization. Here is an example as I was creating a new project.

![AD-GS-Repos-Image1](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image1.png){: width="549" }

I proceeded with selecting Git as the version control for this project.<!--more-->

Once the project was created the Repos tab provided me three options to populate the repository:

-clone this empty repo to my local computer

-push an existing (local) repo that I have on my computer

-import a repository (from an external source)

![AD-GS-Repos-Image2](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image2.png){: width="865" }

In the notes below I walk through all the options one by one. Let's start with Option A.

## Option A: Clone to your computer

This is by far the simplest of the approaches. Select this option if you currently have no code related to your project in any repository... as in, if this is a green-field project on which no work has started; no code exists.

*Note: I had to create a separate project for this example.*

There are two ways to clone this empty repository.

![AD-GS-Repos-Image12](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image12.png){: width="899" }

Click on the copy button and grab the URL (as shown above)

On our local, I created an empty folder where I'd want to host this repository. For e.g. C:\Git\kundusoRepo\Projects

I then opened a command prompt and pasted the command to clone the repository

`git clone https://littlecoding.visualstudio.com/Project-04/_git/Project-04`

As soon as I hit enter, I was requested for my Microsoft credentials.

![AD-GS-Repos-Image13](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image13.png){: width="961" }

After I entered them, I got a message (warning) that I cloned an empty repository. Which is true.

On my local, I just had a new folder created inside "Projects" titled Project-04 with only a .git folder.

Here is how the .config file looked

![AD-GS-Repos-Image15](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image15.png){: width="787" }

We're all set after which I followed the same approach as with any git setup which is:

`git add .

git commit -m ""

git pull

git push`

...and after the last command, the code from our local repo would be available on the AzureDevops project repository.

## Option B: Push an existing repository from the command line

I had a windows service project that was in progress and in this example I tried to add that project to this repository. I had a couple of commits to that project on my local git instance.

On my local machine, here is my project directory.

![AD-GS-Repos-Image3](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image3-1.png){: width="550" }

The .git folder is hidden, with a config file inside. Here is the image of the contents of the file.

![AD-GS-Repos-Image4](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image4.png){: width="420" }

As can be seen, there is no remote URL segment, only the standard core. I then ran the git remote add origin command and captured the changes.

![AD-GS-Repos-Image5](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image5.png){: width="654" }

Two changes took place -the config file got updated and I was prompted for my Microsoft account login since the project I have is under my MS ID.

![AD-GS-Repos-Image6](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image6-1.png){: width="415" }

...and here is a trail of what happened after I confirmed my account.

![AD-GS-Repos-Image7](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image7.png){: width="652" }

...and this is how the config file looked after the above git commands were executed (note the extra remote and branch segments that got added)

![AD-GS-Repos-Image8](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image8.png){: width="645" }

I navigated back to our Azure DevOps project and refreshed the Repos tab. This showed the project and commit history of our project.

![AD-GS-Repos-Image9](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image9.png){: width="1091" }

...and that is how I added a local git repo to the Azure Dev)ps instance.

## Option C: Import a repository

Click on Import on the Repos landing page. We got two options:

-import a Git repository

-import from TFVC (and there are some suggestions on how to import from TFVC to Git)

![AD-GS-Repos-Image16](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image16.png){: width="881" }

In this example, I imported from a Github repository that I created a while back.

![AD-GS-Repos-Image17](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image17.png){: width="440" }

It took a few seconds to import the repository (since there was little history) and once that was done... I was able to view history on Azure DevOps project's portal.

![AD-GS-Repos-Image18](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image18.png){: width="1123" }

Now that I had a repository on Azure DevOps, I could clone that to my local and work off of that repository. Or if I already had cloned an empty one (as shown in Option A), I could do a git pull and get all the artifacts along with history onto my local.

![AD-GS-Repos-Image19](/assets/images/2020/03/getting-started-with-azure-devops-add-a-repo/ad-gs-repos-image19.png){: width="913" }

Once I make updates (git add. -> git commit) to our local git repository it is a good idea to push to our Azure DevOps repository.

The same sequence is followed... git pull, resolve conflicts if any, git push.

These are the three options for how I was able to add code to my Azure DevOps project.

Next, [Part 4: Getting started with Azure DevOps -create a build agent](/2020/02/19/getting-started-with-azure-devops-create-a-build-agent/)
