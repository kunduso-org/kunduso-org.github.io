---
title: "Create an Amazon Managed Grafana workspace using Terraform"
date: 2022-11-12 12:40:12 +0000
categories:
  - "AWS"
  - "Terraform"
tags:
  - "Amazon Managed Grafana"
  - "AWS"
  - "Terraform"
image: /assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-1-2.png
---

In this note, I describe the steps to provision a new Amazon Managed Grafana workspace using the AWS Terraform provider.

<!--more-->

***Grafana*** is an open-source observability tool to visualize data. It provides charts, graphs, and alerts for the web when connected to supported data sources.

Per **[AWS-Docs](https://docs.aws.amazon.com/grafana/latest/userguide/what-is-Amazon-Managed-Service-Grafana.html)**, Amazon Managed Grafana is a fully managed and secure data visualization service that you can use to instantly query, correlate, and visualize operational metrics, logs, and traces from multiple data sources. In addition, Amazon Managed Grafana makes it easy to deploy, operate, and scale Grafana.

A pre-requisite to creating an Amazon Managed Grafana workspace is to *enable AWS organizations* in your AWS account. You may read about that here: [knowledge-center-get-started-organizations](https://aws.amazon.com/premiumsupport/knowledge-center/get-started-organizations/).

**Note:** Terraform must access the AWS Cloud to provision and manage resources. It does so by **securely** accessing the `access_key` and the `secret_key` stored in Azure DevOps. I have the procedure detailed in this post: [manage-secure-variables-with-azure-devops-library-and-azure-pipelines](/2022/03/30/manage-secure-variables-with-azure-devops-library-and-azure-pipelines/).

If you want the code repository handy as you walk through the steps, here's the link to my **GitHub repo:  [aws\_managed\_grafana\_workspace\_dashboard](https://github.com/kunduso/aws_managed_grafana_workspace_dashboard)**. You will have to navigate to the `amg_workspace` folder for the code on Amazon Managed Grafana workspace.

## Pre-requisite

Create an Amazon Identity and Access Management (IAM) user to manage the resources this Terraform stack provisions. Store the `access_key` and `secret_key` of the user in Azure DevOps Library. If you are cautious and want to use a tight IAM permission policy, I have that in the repository: `aws-iam-policy.json`. This tackles only the grafana section of the code. And here is the path to the IAM permission policy to manage the Terraform state file in an s3 bucket: `aws-iam-tf-statefile-policy.json`. Attach these two policies to the IAM user whose credentials are stored in Azure DevOps Library.

Creating and accessing an Amazon Managed Grafana workspace has five steps.

### Step 1: Create an Identity Center user

Before creating a user, you must enable "IAM Identity Center" in your AWS account. You can search for the service in your account, and if the service is not enabled, you will be greeted with the following image. Click on the Enable button.

![67-image-2](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-2.png){: width="445" }

***Note:** When I wrote this post in 2022, the AWS provider version 4.29.0 did not support the IAM Identity Center user resource. However, as of January 2024, support for this resource is available in the current version, 5.32.0. so I wrote a [small extension to this note](/2024/01/16/create-an-amazon-managed-grafana-workspace-and-identity-store-user-using-terraform/) describing how to manage the `aws_identitystore_user` resource using Terraform. So, you will still have to manually enable the IAM Identity Center feature (above), but everything described (below) until Step 2 in this note is automated using Terraform. Please refer to that note as you create the Amazon Managed Grafana workspace using Terraform.*

Once enabled, you may create an IAM Identity Center user by navigating to the Users on the left-hand panel and clicking "Add User."

![67-image-3](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-3.png){: width="423" }

I provided the below info and proceeded with creating a user.

![67-image-4](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-4.png){: width="1113" }

I received the username, one-time password, and a link to the AWS access portal on confirmation. I saved the information which I will require in step 5.

I could see the user on successful creation on the portal. I then clicked on the username and saved the associated User ID. This information is required in step 4 below by Terraform.

![67-image-5](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-5.png){: width="1381" }

At an enterprise level, technical architects **can select a separate identity provider.** In my case, however, I proceeded with the **IAM Identity Center** directory. Here is a link to the [AWS-Docs](https://aws.amazon.com/iam/identity-center/?nc=sn&loc=2&dn=2) if you are new to IAM Identity Center.

*Note: Can Terraform help in provisioning an IAM Identity Center user? I have yet to try that.*

### Step 2: Manage access for Amazon Managed Grafana workspace

An Amazon Managed Grafana workspace hosts dashboard/s to display data. In my case, the data source for the dashboard was Amazon CloudWatch. So I created a role that the Grafana workspace could assume to access the data. I achieved that by attaching a policy to the role. If you have worked with IAM roles, you'd know that there are two policies attached to an IAM role: the assume role policy (who can assume this role) and the IAM policy (what can be done to which resources and in my case, access the Amazon Cloudwatch logs).

![67-image-11](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-11.png){: width="535" }

The above code states that only an Amazon Managed Grafana workspace can assume the `tf-grafana-assume` IAM role. Then I created an IAM policy that allowed access to the Amazon Cloudwatch logs and metrics.

![67-image-12](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-12.png){: width="484" }

And finally, I attached the policy with the desired permissions to the role that the Amazon Managed Grafana workspace can assume.

![67-image-13](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-13.png){: width="733" }

### Step 3: Create an Amazon Managed Grafana workspace

You will rarely create and continuously update your Amazon Managed Grafana, so creating it manually via the AWS console should also be acceptable. However, having worked with Terraform and coming from a DevOps background, I automate as much as possible. I used the `aws` provider to provision the following resource (`aws_grafana_workspace`), where I stated the type of resource, the name of the Amazon Managed Grafana workspace, the role that the workspace can assume, and a few other necessary associated features.

![67-image-9](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-9.png){: width="717" }

### Step 4: Grant access to the Amazon Managed Grafana workspace

In this step, I attached the user created in step 1 with the workspace created in step 3 with the following piece of Terraform code.

![67-image-10](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-10.png){: width="751" }

The `user_ids` value is the same as that I saved in Step 1 above.

I have the Terraform stack and the pipeline to deploy the *amg-grafana-stack* at my GitHub repository - [aws\_managed\_grafana\_workspace\_dashboard](https://github.com/kunduso/aws_managed_grafana_workspace_dashboard). You will have to navigate to the `amg_workspace` folder for the code on Amazon Managed Grafana workspace. So that you know, you will have to tweak the code (only `backend.tf`) since the configuration (to store the state file) is for my use case.

After the [CI build ran successfully](https://littlecoding.visualstudio.com/Open-Project/_build?definitionId=33&_a=summary), I verified on the AWS console that Terraform created the Amazon Managed Grafana workspace and associated the correct user with the ADMIN role.

![67-image-6](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-6.png){: width="1429" }

### Step 5: Log in to the Amazon Managed Grafana workspace

I used the Grafana workspace portal URL available on the Workspaces page and the credentials saved in step 1 to log in to the Amazon Managed Grafana workspace. And I was greeted with the familiar home page of an Amazon Grafana Managed workspace.

![67-image-8](/assets/images/2022/11/67-create-an-amazon-managed-grafana-workspace-using-terraform/67-image-8.png){: width="768" }

You might be asked via the login prompt to change your password if you still need to.

I could see the buttons on the left-hand side to create/manage the dashboards, access, and data source configurations. **If my access did not have the gear icon, that would mean I do not have Admin permission.**

The next step after creating the workspace is to add a data source, create folders (optional), and create a dashboard/s inside the Amazon Managed Grafana workspace. I have covered that in my next note  -[Create an Amazon Managed Grafana dashboard using Terraform and Azure Pipelines](/2022/12/03/create-an-amazon-managed-grafana-dashboard-using-terraform-and-azure-pipelines/).

And that brings us to the end of this note. Let me know if you have any questions or suggestions. For example, creating the Identity center user via Terraform would improve the process. If you know how to do that, please share it with me.
