---
title: "Exploring Azure Pipelines, Terraform, and Powershell"
date: 2021-02-25 14:19:22 +0000
categories:
  - "Azure Devops"
  - "Powershell"
  - "Terraform"
tags:
  - "azure pipeline"
  - "azuredevops"
  - "Powershell"
  - "Terraform"
image: /assets/images/2021/02/exploring-azure-pipelines-terraform-and-powershell/35.exploring-ap-tf-ps-image1.png
---

As of this writing [Feb 2021], if you've used the [Terraform extension from Microsoft DevLabs](https://marketplace.visualstudio.com/items?itemName=ms-devlabs.custom-terraform-tasks), you'd have noticed that there is support for only a tiny set of Terraform commands out of the box. These are `init`, `validate`, `plan`, `validate and apply`, and `destroy`.

<!--more-->

![35.Exploring-AP-TF-PS-image2](/assets/images/2021/02/exploring-azure-pipelines-terraform-and-powershell/35.exploring-ap-tf-ps-image2.png){: width="761" }

**But Terraform has many commands: `fmt`, `import`, `output`**, `show`, `taint`, `workspace`, etc., **which are not referenced by the Terraform task (from Microsoft DevLabs).** **What are the options if I want to use those?** Yes, a few more extensions are available, like the one by Charles Zipp -but as of now, those are to provision resources in Azure Cloud only. I, however, was interested in provisioning and managing resources in AWS. And so I explored an option -my favorite automation and scripting ally --**POWERSHELL**!!!

Working with Powershell, **I achieved my integration goal, namely using Azure Pipelines and Terraform with Powershell to provision resources in AWS.** In this post, I list the steps to deploy that.

Before we begin with the automation process, there are a few **pre-requisites** we need to have. These are:

-AWS IAM user with permission to create (administer) an Amazon VPC and manage (administrator) an Amazon S3 bucket (for remote state)

-existing Amazon S3 bucket details to store the remote state

-a GitHub repo containing Terraform configuration files

-an Azure DevOps project

**The first step is to install Terraform.** There are two paths that a project can take while deciding the build infra, self-hosted, or Azure Pipelines hosted.

![35.Exploring-AP-TF-PS-image3](/assets/images/2021/02/exploring-azure-pipelines-terraform-and-powershell/35.exploring-ap-tf-ps-image3.png){: width="873" }

If you build on an Azure-supplied VM, then the installer task makes sense since we do not manage the build machine.

If you have a self-hosted box, you may decide to have a dedicated VM to build all Terraform configuration pipelines. In that case, you may have Terraform installed on that VM. The installation steps are easy to follow.

-select the TF version from [Terraform download](https://releases.hashicorp.com/terraform/)

-download the installer and unzip

-add the path to Terraform.exe to PATH environment variable

-open a new PowerShell console and type in "terraform version". You should get the same version that you selected to download.

Here is a link for detailed steps: [Install Terraform](https://learn.hashicorp.com/tutorials/terraform/install-cli)

The other option, even though a self-hosted build VM is used, is to use the Terraform tool installer task (from Microsoft DevLabs) as the first step in a pipeline.

On the other hand, if you build on an Azure-supplied VM, then the installer task makes sense since we do not manage the build machine.

Either way, I think the installer task provides more flexibility since we are not tied to a single version to compile all the Terraform Configuration files.

Once Terraform is installed, while configuring an Azure pipeline, we can follow the same sequence of steps we would when working from on our personal laptop/local.

I had worked on provisioning an Amazon S3 bucket in my [previous two notes](/2021/02/17/azure-pipelines-yaml-and-terraform-to-provision-aws-s3/), and so here, I provision an Amazon VPC and add two subnets in the exercise. As is good practice, I have a remote backend for the configuration.

I stored the Terraform configuration files along with the Azure-pipelines.yaml file. The flow in a yaml file is described below.

### Step 1: Install Terraform

I installed Terraform with the Terraform tool installer task because I have the build machine hosted in Azure pipelines. You need to have the Terraform extension installed for the Azure DevOps project to use this step.

<script src="https://gist.github.com/kunduso/1fccf22ea04b8ce07691331c9beb08c5.js"></script>

### Step 2: Terraform init

<script src="https://gist.github.com/kunduso/4816eeecabb7c81553dec939b204119f.js"></script>

Using Azure DevOps as an orchestrator, I provided the remote backend bucket to store the tfstate file, the key (tfstate file), and the user's region and credentials. Here the bucket (*skundu-terraform-remote-state*) and key (*tf/ADO-TF-VPC-Int/terraform.tfstate*) values are specific to the current Terraform configuration. The credentials (access key and secret key) are specific to the IAM user that is being used to provision the resources in AWS.

### Step 3: Terraform validate

<script src="https://gist.github.com/kunduso/a614b8f61898d1af1446febaed159136.js"></script>

The validate command with the " -json" flag displays the result of a syntatic and consistency check on the Terraform configuration files.

### Step 4: Terraform plan

<script src="https://gist.github.com/kunduso/fb533998747779c78d78abe4ee0e79da.js"></script>

Terraform plan creates an execution plan. The "-out application.tfplan" creates a file by that name which is then used in the next step to provision the resource.

### Step 5: Terraform apply

<script src="https://gist.github.com/kunduso/ce873303449dc9446f191097f4f4d200.js"></script>

Terraform apply is the last step in provisioning a resource and the "application.tfplan" generated in the previous step is referred here.

And that brings us to the end of how to use Terraform, Azure DevOps, and Powershell to provision a resource in AWS. It is exciting that the terraform commands under the Powershell block in azure-pipelines.yaml run just as they would from the command line on our local laptop. Using Powershell to execute Terraform steps opened up many possibilities as I tried automating that using Azure DevOps. I hope you found this post useful.
