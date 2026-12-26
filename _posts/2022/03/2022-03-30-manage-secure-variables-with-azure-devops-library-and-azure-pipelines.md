---
title: "Manage secure variables with Azure DevOps Library and Azure Pipelines"
date: 2022-03-30 01:33:00 +0000
categories:
  - "Azure Devops"
tags:
  - "Azure DevOps Library"
  - "Azure DevOps variable group"
  - "azure-pipelines"
image: /assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-1-1.png
---

Quite often, I use **secure variables in Azure Pipelines**. However, though I want to use them, I do not intend on sharing the values of the variables in the code or logs due to security. Hence I required a variable store that was secure and, at the same time, easily accessible by Azure Pipelines.

<!--more-->

I found the solution in **Azure DevOps Library**. In this note, I'll demonstrate how to create a variable group, store secure values, and reference the variables in the Azure Pipelines YAML file. I'll also show you that the Azure pipelines log won't expose the variable's value.

The **variable group** option is available under Azure DevOps project  -> Pipelines  -> Library  -> Variable groups.

A variable group has a name, a set of variables and associated values, and pipeline permissions. Pipeline permissions is a list of pipelines in the project that have access to the variables and corresponding values in the variable group.

The below image is of a variable group with the name `demo-one`.

![63.Image-2](/assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-2.png){: width="576" }

This variable group has two variables `SecureVariable` and `UnsecureVariable`. The value of `SecureVariable` is masked due to the lock I placed on the value.

![63.Image-3](/assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-3.png){: width="835" }

The last step is to associate the variable group with a pipeline. Please note that the pipeline should exist before adding permissions to the variable group.

![63.Image-6](/assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-6.png){: width="551" }

I clicked on the pipeline permissions and provided the pipeline name that required access to this variable group.

In the `azure-pipelines.yaml` file, I accessed the variable group via the variables keyword. You may read more about that at [use-a-variable-group](https://docs.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups?view=azure-devops&tabs=yaml#use-a-variable-group).

![63.Image-4](/assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-4.png){: width="337" }

You may access the `azure-pipelines.yaml` file from my GitHub repository: [TestProjects](https://github.com/kunduso/TestProjects). This pipeline only displays the values of variables accessed from the library variable group.

I triggered a pipeline run with the pipeline and library variables in place. You may access the same here - [kunduso.TestProjects.add-library-variables](https://littlecoding.visualstudio.com/Open-Project/_build/results?buildId=266&view=results).

And if you access the jobs, you will see that the value of the `SecureVariable` was masked, even in the logs. While the value of `UnsecureVariable` was not.

![63.Image-5](/assets/images/2022/03/63-manage-secure-variables-with-azure-devops-library-and-azure-pipelines/63.image-5.png){: width="688" }

There are several ways to pass variables (secured and unsecured) to Azure DevOps pipelines. I found the option of using the Library variable group **simple to use and sufficiently secure for my needs**. I hope this note helped you understand the underlying concept of associating and accessing variables in Library and Azure Pipelines. Please do not hesitate to reach out if you have any questions or suggestions.
