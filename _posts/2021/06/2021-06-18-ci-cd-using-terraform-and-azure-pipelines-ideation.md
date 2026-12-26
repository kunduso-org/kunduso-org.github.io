---
title: "CI/CD using Terraform and Azure Pipelines -ideation"
date: 2021-06-18 05:02:29 +0000
categories:
  - "Terraform"
tags:
  - "Terraform"
image: /assets/images/2021/06/41-ci-cd-using-terraform-and-azure-pipelines-ideation/41.image-1.png
---

After writing a few notes on "Azure DevOps and Terraform," I thought of exploring the idea of integrating Azure DevOps and Terraform a little further.

Generally speaking, in Azure Pipelines (classic editor), a build definition (pipeline in Azure DevOps services) is used to compile and package an artifact. Then, under Releases, we have a release definition associated with the build definition used to deploy the artifacts across different environments like -Dev, Test, Stage, and Prod. These environments consist of different stages and can be mapped to separate deployment groups. The Azure DevOps pipeline enables us to build once and deploy multiple -across environments.

<!--more-->

Note: I have a [**separate note**](/2020/05/15/getting-started-with-azure-devops-create-a-build-pipeline-part-2-classic-editor/) where I write in detail about Pipelines and their components.

Terraform, as we know, is an infrastructure automation tool that follows the sequence of `init -> validate -> plan -> apply` (and if necessary, `destroy` too). So the idea was to use both Azure DevOps and Terraform to automate infrastructure provisioning across environments.

That meant that I had to map the Terraform commands into Azure pipelines build definition and release definition. In a traditional CI/CD approach, we compile and create the package in CI (continuous integration). However, in the case of Terraform, there is no code to compile. And then, in CD (continuous deploy), we apply the package to an environment. I realize that terraform plan and terraform apply belong to CD because they are environment specific and will vary from environment to environment. And hence, by the rule of elimination, `terraform init` and `terraform validate` belong to CI. There is no hard and fast rule as such. I attempt to retrofit terraform workflow with Azure DevOps.

In the case of an Azure DevOps build definition, the workflow would look something like below:

-checkout files from code repo,

-run `terraform init`, which downloads all dependencies and initializes the backend to store the remote state. It is at this stage that we also provide credentials (AWS or Azure) to be able to communicate with the remote state

-run `terraform validate`, which checks for correctness of syntax,

-create a package with the .terraform folder and the .tf files in it.

The package is then ready to have `terraform plan` and `terraform apply` run on them, which belongs to the continuous deploy step defined in a release definition.

So the release definition workflow would look like this:

-download the package from the associated build definition,

-run `terraform plan`

-run `terraform apply`

Conceptually, this would work but has certain limitations.

The idea of a CI/CD pipeline is to build once-deploy multiple. However, a terraform configuration has a remote state where terraform stores the state file of changes applied to an environment. Terraform stores the remote state configuration value in a backend.tf file, and that file cannot have any variables.

Here is an example of a backend.tf file in case of AWS:

<script src="https://gist.github.com/kunduso/6e1dba046e7889ec08f6b931175757ae.js"></script>

Effectively, there is an S3 bucket and a key, and these cannot be variables.

And here is an example of a backend.tf file in case of Azure:

<script src="https://gist.github.com/kunduso/8452cbd4f83f716dfd9f032f86a68473.js"></script>

Let me explain through an example. Say I have a terraform configuration to provision a virtual machine in AWS. The requirement is to provision the VM in the following four environments: Dev, Test, Stage, and Prod. Generally, it is a good security practice to map environments to separate AWS accounts. And when it comes to a CI/CD pipeline, the changes need to flow from environment to environment. Hence, a typical Azure DevOps CI/CD pipeline can have a workflow like: deploy to Dev environment -> validate the change in Dev environment->deploy to Test environment-> validate the change in Test environment ->deploy to Stage environment -> validate the change in Stage environment->deploy to Prod environment-> validate the change in Prod environment. By having separate stages, we can protect a higher environment from having un-validated changes introduced.

In such a scenario, how do we manage to apply the Terraform configurations across different environments?

And as I had mentioned, we cannot have variables in the backend.tf, which implies that we cannot extend the remote state such that for the Dev environment, the remote state is such, and for Test, it is such. There can be only one value there.

Hashicorp had thought of this, and they introduced the concept of **workspaces**. A terraform workspace allows the backend to extend such that we can use it to store the remote state of different environments.

I hope this note helped you understand the limitation that I presented. Please read [my following note where I do a deep dive on terraform workspace.](/2021/06/19/terraform-workspace-with-multiple-aws-accounts/) I then implement the idea discussed using YAML-based Azure pipelines and Powershell in the next note titled  -[CI/CD of Terraform workspace with YAML based Azure Pipelines](/2021/07/10/ci-cd-of-terraform-workspace-with-yaml-based-azure-pipelines/).
