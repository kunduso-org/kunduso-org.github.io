---
title: "Creating IAM assume-role relationship between two AWS accounts"
date: 2021-06-05 06:00:00 +0000
categories:
  - "AWS"
  - "Policies"
tags:
  - "aws iam"
  - "aws policy"
  - "aws role"
image: /assets/images/2021/06/creating-iam-assume-role-relationship-between-two-aws-accounts/42.-image-1.png
---

In this post, I discuss step by step using AWS CLI how to create a **trust relationship** between a user in the **Trusted account** and a role in the **Trusting account**. The idea is, in the end, we will have the credentials of a user in the Trusted AWS account that can manage resources in the Trusting AWS account.

<!--more-->

**Note:** If you work with AWS, IAM is a necessary concept, and I think time spent understanding that is rewarding. AWS docs are the best place to learn in detail about them. Here is the link to [AWS Docs](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html). I was particularly interested in AWS IAM Roles and found this [note interesting](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_terms-and-concepts.html).

So that we are all on the same page, here are some entities that I'll be referring to. Two AWS accounts -a **trusted account** and a **trusting account**, an AWS **IAM user** created in the trusted account, a **role** created in the trusting account, an **STS policy** attached to the user in the trusted account, and an **assume rule policy** and a **permissions policy** attached to the role in the trusting account.

A role in AWS IAM is similar to an AWS IAM user, with specific policies attached that determine the level of access to the resources listed in the policy. However, *a role does not have an access key and secret key that an IAM user has*. A role is assumed by an IAM user from the same account or from a different account with whom a trust relationship is set.

## How does this work?

This concept involves two AWS accounts, and hence there is a list of actions to be performed on the trusting account and the trusted account. Before we delve deeper, let me differentiate between the two. **A trusting account hosts the role** to perform operations in the account. **The trusted account hosts the user,** which assumes the role in the trusting account.

![42. Image-2](/assets/images/2021/06/creating-iam-assume-role-relationship-between-two-aws-accounts/42.-image-2.png){: width="570" }

In 8 steps, I list how to setup the relationship using AWS CLI. Steps 1 to 4 are performed on the **trusting account side** and the rest on the **trusted account side**. And since we're using the AWS CLI, ensure that we are logged into the correct account.

### Step 1: Create a policy document JSON-file that has a Principal associated with the `sts:AssumeRole` action

This policy states that any user that belongs to `Principal` can assume a role using this policy.

Here is the gist of that file.

<script src="https://gist.github.com/kunduso/2449d127c428cc53e619b0bfa7e88d3a.js"></script>

I stored that file as `assume-role-policy.json` in a folder where I ran the rest of the AWS CLI commands.

### Step 2: Create a role and associate the above policy document with that role

The association implies that the role can now be assumed by any user that belongs to the `Principal` specified in the policy. The command to run is:

`aws iam create-role --role-name "Assume-Role-1" --assume-role-policy-document file://assume-role-policy.json`

The ARN of the role was included in the output I received. Please take note of that. It will be something like: `"Arn": "arn:aws:iam::$(TrustingAccountID):role/Assume-Role-1"`

### Step 3: Create a policy from a policy document JSON-file that lists the kind of access and to which AWS resources

Here is the JSON file of the policy which provides full access to S3.

<script src="https://gist.github.com/kunduso/0b031b9735e96aaf819ca7172b817df4.js"></script>

I saved the policy document as `assume-role-policy.json` and used the below command to create the policy from the above policy document.

`aws iam create-policy --policy-name Custom-Policy-For-Role-1 --policy-document file://role-policy.json`

The ARN of the policy was included in the output. Please take note of that. It will be like:`"Arn": "arn:aws:iam::$(TrustingAccountID):policy/Custom-Policy-For-Role-1"`

### Step 4: Attach policy to the role

Attach the policy created in step 3 to the role created in step 2. This implies that the role has (a) permissions to perform specific actions on particular AWS resources only and (b) can be assumed by a user from the trusted account. The command to run that is:

`aws iam attach-role-policy --role-name "Assume-Role-1" --policy-arn "arn:aws:iam::$(TrustingAccountID):policy/Custom-Policy-For-Role-1"`

There is no output if the association is successful.

Now switch to the trusted account on AWS CLI.

### Step 5: Create a user in the account

I used the below command to create a user.

`aws iam create-user --user-name "user-1"`

The ARN of the user was included in the output. Please take note of that. It will be something like: `"Arn": "arn:aws:iam::$(TrustedAccoutID):user/user-1"`

### Step 6: Create an `sts:AssumeRole` action policy from a policy document

Create a policy from a policy document JSON-file that allows the `sts:AssumeRole` action on the role in the trusting account.

Here is the gist of that file.

<script src="https://gist.github.com/kunduso/ecd91fb780ffaf4cd5dbe5bc80ceeaec.js"></script>

The command to run is:

`aws iam create-policy --policy-name Custom-Assume-Role-Policy --policy-document file://assume-role-policy-trusted.json`

The ARN of the policy was included in the output. Please take note of that. It will be like: `"Arn": "arn:aws:iam::$(TrustedAccoutID):policy/Custom-Assume-Role-Policy"`

### Step 7: Attach policy to the user

Attach the policy created in step 6 to the user created in step 5. I used the below command to attach the policy with the user.

`aws iam attach-user-policy --policy-arn "arn:aws:iam::$(TrustedAccountID):policy/Custom-Assume-Role-Policy" --user-name "user-1"`

There is no output if the association is successful.

### Step 8: Generate access and secret key for the user and store them securely

I used the below command to generate access keys for the user.

`aws iam create-access-key --user-name "user-1"`

I received the output that contained the **AccessKeyId** and **SecretAccessKey.** Store these keys securely.

After following the above eight steps, **I managed resources in the trusting account using the credentials of the user in the trusted account.** I hope you found this note helpful, and let me know if there are any questions or suggestions.
