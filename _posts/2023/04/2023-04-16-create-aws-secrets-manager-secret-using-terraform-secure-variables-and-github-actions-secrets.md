---
title: "Create AWS Secrets Manager secret using Terraform secure variables and GitHub Actions secrets"
date: 2023-04-16 07:53:05 +0000
categories:
  - "AWS"
  - "checkov"
  - "GitHub Actions"
  - "Terraform"
tags:
  - "AWS"
  - "AWS Secrets Manager"
  - "CI/CD"
  - "devsecops"
  - "github"
  - "GitHub Actions"
  - "pipeline"
  - "Terraform"
image: /assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-1.png
---

A little while back, I encountered an exciting use case requiring me to use GitHub Actions secrets. The use case was to create an AWS Secrets Manager secret resource using Terraform in a CI/CD pipeline.

<!--more-->

An AWS Secrets Manager secret is a resource to store secure credentials. In the past, I created an AWS Secrets Manager resource using Terraform from my laptop. I did this by storing the secret value in the `tfvars` file and ensuring that the `tfvars` file is not part of the repository using the `.gitignore` file. Since the secret value was not committed to the repository, the approach worked fine in that case. However, how do you do that when provisioning resources with secure values via a pipeline using Terraform configuration code? Enter **Github Actions secrets**  -*a secure information transfer mechanism for GitHub Actions pipelines.*

**⚠️ Security Update (December 2025):** While this approach secures secrets during deployment, it still exposes them in Terraform state files. For complete security, see my updated implementation: [Eliminate sensitive values from Terraform state using write-only attributes](/2025/12/22/eliminate-sensitive-values-from-terraform-state-using-write-only-attributes/).

In this note, I detail all the nuances of creating an **AWS Secrets Manager secret using Terraform and GitHub Actions.**

Before working on this use case, please understand two critical concepts associated with deploying Terraform configuration to the AWS cloud using GitHub actions.

**Concept#1:** [Securely integrate AWS Credentials with GitHub Actions using OpenID Connect](/2023/02/28/securely-integrate-aws-credentials-with-github-actions-using-openid-connect/)

**Concept#2:** [CI-CD with Terraform and GitHub Actions to deploy to AWS](/2023/03/07/ci-cd-with-terraform-and-github-actions-to-deploy-to-aws/)

Once you are comfortable with the above two concepts, you can move to the next section in this use case.

There are three aspects to this use case.

1. **Store** the secret value in a GitHub repository secret
2. Securely **transfer** the GitHub repository secrets to Terraform, and
3. The Terraform configuration to **create** the AWS Secrets Manager secret.

In the following few paragraphs, I will walk you through each aspect. If interested, please access my **GitHub** [`repository: add-aws-secretsmanager-terraform`](https://github.com/kunduso/add-aws-secretsmanager-terraform) and follow along.

### 1. Store the secret value in a GitHub repository secret

Each GitHub repository can store secure variables  -navigate to the Settings Tab and under the Security category, Secrets and variables -> Actions. This option can be used to store variables and secrets. For example, below is a screenshot of a secret I added.

![74-image-2](/assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-2.png){: width="937" }

After reviewing the correct value, I clicked the "Add secret" button. Once a secret is added to GitHub Actions secrets, one cannot view the value. For this use case, I stored three secrets in GitHub Actions secrets.

![74-image-3](/assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-3.png){: width="772" }

### 2. Securely transfer the GitHub repository secrets to Terraform

As I mentioned in [concept#2 above, CI-CD with Terraform and GitHub Actions to deploy to AWS](/2023/03/07/ci-cd-with-terraform-and-github-actions-to-deploy-to-aws/), Terraform is invoked via the GitHub Actions pipeline. GitHub Actions secrets are accessible to the pipeline via the `${% raw %}{{ secrets.SecretName }}{% endraw %}` construct where `SecretName` is `VariableOne` in our use case. I passed the values to Terraform during the `terraform plan` and `terraform apply` step in the `terraform.yml` pipeline that I stored in the `.github\workflows` folder in my GitHub repository.

Below is an image of the `terraform apply` step:

![74-image-6](/assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-6.png){: width="853" }

### 3. The Terraform configuration to create the AWS Secrets Manager secret

I stored two types of AWS Secrets Manager secrets in the Terraform configuration file [`secretmanager.tf`](https://github.com/kunduso/add-aws-secretsmanager-terraform/blob/main/secretmanager.tf)  -one as a secret string and the other as a key-value pair.

After committing the changes to my local repository, I pushed the changes up to the remote repository in GitHub. That action triggered a couple of pipelines; the [checkov scan](https://github.com/kunduso/add-aws-secretsmanager-terraform/actions/workflows/code-scan.yml) of the terraform configuration and a [terraform pipeline](https://github.com/kunduso/add-aws-secretsmanager-terraform/actions/workflows/terraform.yml) run. Next, I created a pull request and merged the changes to the `main` branch. This merge operation triggered another pipeline run with the `terraform apply` step enabled.

After the pipeline succeeded, I logged into my AWS account and navigated to AWS Secrets Manager -> Secrets. Then I clicked on the "retrieve secret value" button to access the values of these secrets. Next, I reviewed the secrets that GitHub Actions created using the Terraform configurations there. As you can see from the screenshot below, two types of secrets were available -one is a plaintext secret, while the other is a key-value pair. And GitHub Actions provisioned the AWS Secret Manager secrets without exposing the secure values.

![74-image-5](/assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-5.png){: width="937" }

![74-image-4](/assets/images/2023/04/74-create-aws-secrets-manager-secret-using-terraform-secure-variables-and-github-actions-secrets/74-image-4.png){: width="1054" }

I hope this was a helpful note to understand how to manage secure variables for AWS cloud resources using Terraform and GitHub Actions. **However, this approach still stores secrets in plain text within Terraform state files.** For production environments, consider the enhanced security approach using [write-only attributes to eliminate sensitive data from state files entirely](/2025/12/22/eliminate-sensitive-values-from-terraform-state-using-write-only-attributes/). Please do let me know if you have any questions.
