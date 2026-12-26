---
title: "Authenticating Terraform to AWS using IAM user"
date: 2020-11-04 11:09:38 +0000
categories:
  - "AWS"
  - "Terraform"
tags:
  - "authenticating aws with terraform"
  - "aws iam"
  - "Terraform"
image: /assets/images/2020/11/authenticating-terraform-to-aws-using-iam-user/terraform-aws-image1.png
---

In my previous note, I mentioned the [steps to authenticate Azure](/2020/11/03/authenticating-terraform-to-azure-using-service-principal/). In this note, I'll list the steps to authenticate to AWS. The approach will be pretty similar -we create an IAM user with appropriate policies, create/update terraform configuration files, and run the configuration files.

<!--more-->

### Step 1: Create an IAM user

To work with resources in AWS, we need appropriate access -read/modify. In this case, we need an IAM user with programmatic access permission (full access) to Amazon S3. Please attach the appropriate policy (AmazonS3FullAccess) and store the Access key ID and Secret Access key securely. We need those in the next step.

![Terraform-AWS-Image2](/assets/images/2020/11/authenticating-terraform-to-aws-using-iam-user/terraform-aws-image2.png){: width="926" }

### Step 2: Update terraform configuration files

I followed the instructions [here](https://registry.terraform.io/providers/hashicorp/aws/latest/docs) to create the AWS provider usage, authentication, and the instructions to create an Amazon S3 bucket were [provided here](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket). As stated in my previous note, the secured credentials (access\_key and secret\_key) are stored in a .tfvars file. This .tfvars file should not be added to the repository (update .gitignore accordingly).

<script src="https://gist.github.com/kunduso/91c4a8eb850e9ba9d4e63263f5e51511.js"></script>

<script src="https://gist.github.com/kunduso/7416b5da596e93d567fc637c60e5b6a5.js"></script>

### Step 3: Execute terraform trial commands (init -> plan -> apply)

![Terraform-AWS-Image4](/assets/images/2020/11/authenticating-terraform-to-aws-using-iam-user/terraform-aws-image4.png){: width="557" }

After `terraform apply` I was able to verify that an Amazon S3 bucket was created under my AWS profile using Terraform configuration files.

![Terraform-AWS-Image3](/assets/images/2020/11/authenticating-terraform-to-aws-using-iam-user/terraform-aws-image3.png){: width="1056" }

## Conclusion

The purpose of this note was to authenticate Terraform, and we saw that with the creation of the bucket in Amazon S3.

## Other ideas to explore

Is this the best method to authenticate Terraform?

How to provision an EC2 instance in AWS using Terraform?
