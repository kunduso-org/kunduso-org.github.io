---
title: "Migrating a repository from bitbucket to Azure Repos -using powershell"
date: 2020-07-10 05:02:01 +0000
categories:
  - "Configuration Management"
  - "git"
  - "Powershell"
tags:
  - "azure repos"
  - "bitbucket"
  - "git"
  - "migration"
image: /assets/images/2020/07/migrating-a-repository-from-bitbucket-to-azure-repos-using-powershell/21.-migratingfrombbtoar-image0-1.png
---

Picking up from where I left in the [previous note](/2020/07/10/migrating-a-repository-from-bitbucket-to-azure-repos-ui-based), here are the steps involved in migrating a code repository from bitbucket to Azure Repos using powershell.

I’m going to spend some time noting how bitbucket team, project and repos are related to each other. **If you want to go the code directly, here is the [link to the github repository](https://github.com/kunduso/MigrateToAzureRepos).** However, I would advise reading this note (5 mins or less) to understand the internal working of the tool.

<!--more-->

## What is a team in bitbucket?

Per bitbucket -bitbucket Teams makes it simple to create a shared account to consolidate your team-owned repositories and organize your group’s work.

## What is a project in bitbucket from a repository perspective?

Per bitbucket support -a project is a place where you organize your repositories. They add the ability to categorize and group repositories.

Loosely stated -a project can be imagined as a host for the repositories. A repository can belong to only one project.

## What is a repository in bitbucket?

Apart from the obvious, a repository in bitbucket is associated to bitbucket project and bitbucket team.

So you can imagine the relationship between team, project and repositories to be something like:

![21. MigratingFromBBtoAR -image5](/assets/images/2020/07/migrating-a-repository-from-bitbucket-to-azure-repos-using-powershell/21.-migratingfrombbtoar-image5.png){: width="728" }

On the Azure Devops side, we have a similar structure -organization, project and repository. And (like bitbucket), a team project is associated to only one organization and can host multiple repositories.

## *In this case the requirement was to move all the git repositories in all the projects from one team in Bitbucket to one team project of an organization in Azure Devops.*

## Prerequisites

-I had access to all projects and all repositories in bitbucket

-I had admin access in AzureDevops -able to create repositories and push

In order to work with creating Azure repos from the commandline I had to install Azure CLI tool. Accessible [here](https://docs.microsoft.com/en-us/cli/azure/?view=azure-cli-latest).

## Algorithm

Create local folder for clone work

Login to Bitbucket

Get a list of bitbucket teams

For each bitbucket team, get a list of projects associated with that team

-For each projects, get a list of repositories associated with that project

-For each repository,

-clone the repo to local

-check if a repository exists in Azure Repos, if not create one

-push code from local to repo in Azure Repos

continue until all repositories in particular project are migrated

continue until all projects in particular bitbucket team are migrated

continue until all teams in particular bitbucket login are migrated

Logout of bitbucket

Delete local folder

Delete AzureDevps PAT from environment

## Conclusion

Before you give the powershell script a try, please understand the internal working and logic used to migrate the repositories. If needed, before using it, place appropriate checks in place like – just create a list of repositories in bitbucket and on Azure Devops and review if the list is complete. Once you are confident and certain, go ahead and use it to migrate ONLY ONE repository. You can manage that by proper exit statements.

All in all, I’ve found this script quite robust and have used it to migrate all the repositories and (after multiple fixes) worked perfectly fine. I am storing the final version in github for our community to use it.

## Some useful links

[https://community.atlassian.com/t5/Bitbucket-questions/What-is-the-difference-between-a-repository-and-a-project/qaq-p/399774](https://community.atlassian.com/t5/Bitbucket-questions/What-is-the-difference-between-a-repository-and-a-project/qaq-p/399774)

[https://confluence.atlassian.com/bitbucket/group-repositories-into-projects-792497956.html](https://confluence.atlassian.com/bitbucket/group-repositories-into-projects-792497956.html)
