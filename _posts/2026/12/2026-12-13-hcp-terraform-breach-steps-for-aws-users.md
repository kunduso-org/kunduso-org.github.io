---
title: "HCP Terraform was breached. Now what? Steps for AWS users"
date: 2026-12-13 14:11:58 +0000
categories:
  - "AWS"
  - "Terraform"
tags:
  - "HCP Terraform"
  - "security incident"
  - "Terraform"
image: /assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-0.png
---

*Last updated: December 11, 2026, 18:25 UTC, based on HashiCorp's latest bulletin update.*

## In short, if you use HCP Terraform with AWS

1. Delete the `app.terraform.io` OIDC identity provider and stop any HCP Terraform agents. Neither is needed while the service is suspended.
2. Delete any AWS access keys you gave HCP Terraform. If HashiCorp notified you, also rotate every secret in your state files and workspace variables.
3. Search AWS CloudTrail Event history for activity from those credentials and for signs that an attacker set up a way back in.
4. Pin your providers with a dependency lock file and pause automatic upgrades of Terraform and providers.
5. Then close the gaps: OIDC roles scoped per workspace and run phase, least privilege, secrets out of state, logging, and KMS key policies.

If anything in your logs looks wrong, or you are not sure, bring in your security team and open a case with AWS Support. If your organization subscribes to AWS Security Incident Response, engage it as well.

<!--more-->

On December 9, 2026, HashiCorp announced unauthorized access within HCP Terraform (formerly Terraform Cloud) and suspended the service. The same bulletin first reported malicious activity in HashiCorp's CI systems on December 5. Read the full bulletin, [HCSEC-2026-64](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-11-2026/78844).

If you are an HCP Terraform customer who stores the state for all your deployments there, this is terrible news. HCP Terraform does more than store state files. It also runs your `plan` and `apply` workflows, and it stores your cloud credentials and variables. So what can a bad actor do with these? State files can hold secrets in plain text, such as database passwords and private keys. Combined with stored cloud credentials, that is enough to break into your infrastructure and steal customer data. HashiCorp has not said which data was accessed, so treat this as the worst case, not a confirmed one.

On December 11, 2026, HashiCorp posted an update: "A small subset of customers have been impacted, and we have notified those customers directly. HCP Terraform services continue to be suspended while we conduct ongoing security hardening activities in preparation for service restoration."

I hope you did not hear from HashiCorp. However, the update also says: "Our investigation is ongoing. As we have new information to share, including on restoration of services, updates will be provided here."

Not hearing from HashiCorp does not mean your data is safe, at least not yet. And while the service is suspended, you cannot run `terraform plan` or `terraform apply` on any workspace whose state lives in HCP Terraform, not even for an urgent fix.

A note on where I stand: I was a HashiCorp Ambassador from 2022 to 2025, I am a 2026 IBM Champion, and I work at AWS. These views are my own, not my employer's, and my recommendations focus on your AWS cloud infrastructure.

HashiCorp recommends precautions for every Terraform user, whether or not you use HCP Terraform. Pin your providers with a [dependency lock file](https://developer.hashicorp.com/terraform/language/files/dependency-lock), get providers only from official channels such as the Terraform Registry, and pause automatic upgrades of Terraform and providers until the investigation ends.

If you are an HCP Terraform customer, there are two cases from here: HashiCorp notified you, or it did not. I'll cover both, then share AWS security practices you can put in place whether or not you were impacted.

## If HashiCorp notified you

Start with what HashiCorp's notification tells you, such as which workspaces and data were affected, and when. Then take these three steps on the AWS side, in order:

1. Rotate or revoke every credential HCP Terraform held, including the OIDC trust if you use one.
2. Stop any HCP Terraform agents running in your AWS accounts.
3. Review AWS CloudTrail for what an attacker did, and undo it.

### Step 1: Rotate or revoke credentials

Rotate your credentials. As [Ned Bellavance](https://www.linkedin.com/feed/update/urn:li:activity:7537187852242100224/), a fellow HashiCorp Ambassador, put it, assume everything in your state files and workspace variables is exposed. That covers database passwords, private keys, and API tokens in state, plus the VCS connection HCP Terraform uses to read your repositories. For AWS access keys, rotate means delete the old keys, not just create new ones. Note each access key ID before you delete it, because you will search AWS CloudTrail for it later. Are you reusing those keys in other workflows? Delete them anyway, and fix those workflows afterward. If you gave HCP Terraform access keys, either as the `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables or as the provider's `access_key` and `secret_key` arguments, the AWS security best practices section below shows how to replace them with an IAM role.

What if you already have an IAM role that HCP Terraform assumes through OIDC instead of access keys? In that case, you are safer, but not safe. That role's trust policy accepts tokens signed by HCP Terraform, and HashiCorp has not stated whether its token-signing keys were exposed. With the service suspended, no legitimate run needs that trust right now, so remove it until HashiCorp confirms its signing keys are safe. The simplest way is to delete the `app.terraform.io` OIDC identity provider in IAM, in each AWS account that has one. You cannot do this through Terraform right now if your state lives in HCP Terraform, so use the console: in each of those accounts, go to **IAM** > **Identity providers**, select `app.terraform.io`, and choose **Delete**. Before you delete it, note the provider URL and audience so you can re-create it.

![IAM Identity providers page with app.terraform.io selected and the Delete button highlighted](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-1.png){: width="656" }

Deleting the provider costs you nothing today. When HashiCorp confirms its signing keys are safe, re-create the provider the same way you first created it, for example by re-running your bootstrap Terraform configuration. Terraform sees that the provider is missing and creates it again with the same URL, which gives it the same ARN that your trust policies reference. This works only if that configuration does not sign in through this provider.

### Step 2: Stop HCP Terraform agents

Do you run [HCP Terraform agents](https://developer.hashicorp.com/terraform/cloud-docs/agents) in your AWS accounts? Agents let HCP Terraform manage private or isolated infrastructure by running jobs on your own compute, such as an Amazon EC2 instance or an Amazon ECS task. A typical setup has an egress rule that allows traffic to `app.terraform.io`, an IAM role that can manage your AWS resources, and access to AWS Secrets Manager or Parameter Store. An agent runs whatever job HCP Terraform sends it, with the permissions of the EC2 instance's IAM role or the ECS task role.

If you have this setup:

1. **Stop the agents.** Stop the EC2 instances, or scale the ECS service or Auto Scaling group to zero. Stop instances rather than terminate them, so you keep their disks for the investigation.
2. **Revoke active sessions** on the agent's IAM role. Do this after you stop the agents, because revoking does not block new sessions for the role.

   ![IAM Revoke active sessions dialog for the agent's IAM role](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-2.png){: width="656" }

3. **Rotate the secrets** that role could read.
4. **Keep the role.** You need its policies and last-used information for the investigation, and a re-created role gets a new unique ID, and trust policies, key policies, and bucket policies that named the old role will not apply to it.

### Step 3: Review AWS CloudTrail

[AWS CloudTrail](https://aws.amazon.com/cloudtrail/) is the black-box log of your AWS accounts: it records who called which API, where, and when.

So will AWS CloudTrail have information about any malicious activity? Like a bad actor accessing AWS cloud resources with stolen credentials? It depends on what you turned on before the incident. Every account gets 90 days of management events in CloudTrail Event history, per Region, with no trail required. That shows calls such as `CreateUser` or `RunInstances`. Data events, such as reading objects from Amazon S3, are not logged unless a trail or event data store was already capturing them. If an attacker downloaded customer data from S3 and you had no data events enabled, CloudTrail will not show it.

HashiCorp has not said when the unauthorized access began, so search the full 90 days that Event history keeps. IAM is a global service, so its events appear in the US East (N. Virginia) Region.

First, find the identities an attacker could have used, and review every call they made:

- **The leaked access keys.** Filter Event history by **AWS access key** for each key ID you noted before deleting it.

![CloudTrail Event history filtered by the AWS access key lookup attribute](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-3.png){: width="656" }

- **Role sessions from HCP Terraform.** Filter by event name `AssumeRoleWithWebIdentity`, in US East (N. Virginia) and in every Region your Terraform AWS provider uses, because AWS STS calls to Regional endpoints are logged in that Region. Any call through the `app.terraform.io` provider after December 9, when HashiCorp suspended the service, did not come from a legitimate run. Each event lists the temporary access key ID it issued, so filter by that key to see what the session did. Other OIDC providers, such as Amazon EKS service accounts and GitHub Actions, also make the same call, so check each event's `identityProvider` field for `app.terraform.io`.

![CloudTrail Event history filtered by event name AssumeRoleWithWebIdentity, with no matches](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-4.png){: width="656" }

- **HashiCorp's indicators of compromise.** HashiCorp's December 7 bulletin lists three IP addresses and two domains tied to the attacker. Every CloudTrail event records the IP address that made the call, in the `sourceIPAddress` field, so a call from one of those addresses means someone used your credentials from the attacker's infrastructure. Event history cannot filter by IP address, so choose **Download events** in every Region and search the files for the three addresses. If you query your trail's logs in Amazon S3 with Amazon Athena, or already use CloudTrail Lake, which closed to new customers on May 31, 2026, filter on `sourceIPAddress` instead. If your trail logs all Regions, one query covers them all. To check whether your workloads contacted the two domains, search your Amazon Route 53 Resolver query logs, if you had them turned on, because CloudTrail does not record DNS lookups. A clean result does not prove you are safe, because an attacker can use other addresses.

Then search the whole account for what attackers do after they get in, whoever made the call:

- **New ways back in:** `CreateUser`, `CreateAccessKey`, `CreateLoginProfile`, `CreateRole`, `UpdateAssumeRolePolicy`, `AttachRolePolicy`, and `PutRolePolicy`.
- **Attempts to hide:** `StopLogging`, `DeleteTrail`, `PutEventSelectors`, and `DeleteDetector`.
- **Data shared outside your account:** `ModifyDBClusterSnapshotAttribute`, `ModifySnapshotAttribute`, `ModifyDBSnapshotAttribute`, and `PutBucketPolicy`.
- **Resources you did not create:** `RunInstances` and `CreateFunction20150331`, especially in Regions you do not use.

These are the events I would start with, not a complete list. Depending on your AWS workloads, add the calls that create, change, share, or delete resources in the services you run.

To run these searches from the AWS CLI, start with the following commands. They search one account at a time. First, raise the retry limits, because Event history allows two lookups per second, per account, and per Region:

`export AWS_RETRY_MODE=adaptive AWS_MAX_ATTEMPTS=10`

Then search the IAM events, which are all in US East (N. Virginia):

`` for e in CreateUser CreateAccessKey CreateLoginProfile CreateRole UpdateAssumeRolePolicy AttachRolePolicy PutRolePolicy; do aws cloudtrail lookup-events --no-cli-pager --region us-east-1 --lookup-attributes AttributeKey=EventName,AttributeValue=${e} --query 'Events[].[EventTime,EventName,Username,join(`","`,Resources[].ResourceName || `[]`)]' --output text; done ``

![Output of the IAM event search, with names and account IDs redacted](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-5.png){: width="656" }

Then search the Regional events in every enabled Region:

`` for r in $(aws ec2 describe-regions --query 'Regions[].RegionName' --output text); do for e in StopLogging DeleteTrail PutEventSelectors DeleteDetector ModifySnapshotAttribute ModifyDBSnapshotAttribute ModifyDBClusterSnapshotAttribute PutBucketPolicy RunInstances CreateFunction20150331; do aws cloudtrail lookup-events --no-cli-pager --region ${r} --lookup-attributes AttributeKey=EventName,AttributeValue=${e} --query 'Events[].[EventTime,EventName,Username,join(`","`,Resources[].ResourceName || `[]`)]' --output text | awk -v r=${r} '{print r, $0}'; done; done ``

Expect rows from your own automation, such as Terraform runs creating roles or Amazon EKS launching nodes. Judge each row by its `Username` and time.

Will a bad actor's malicious activities be flagged? It depends on the guardrails you placed before the incident. If Amazon GuardDuty was already on, start with its findings, because it analyzes CloudTrail management events for you.

If you find something, export the events and snapshot the affected resources before you change anything. Then delete what the attacker created, revert their policy changes, and remove any sharing they added. If you need help, open a case with AWS Support or AWS Security Incident Response.

## If HashiCorp did not notify you

Even if you have not heard from HashiCorp, there is no reason not to check proactively. You can start with the two steps that cost nothing while the service is suspended: remove the OIDC trust and stop any agents. Then review AWS CloudTrail as described in Step 3. Also rotate any static AWS access keys you gave HCP Terraform anyway, because rotating them costs far less than finding out later that they leaked.

Whether or not your AWS workloads were impacted, treat this incident as a wake-up call. These are the practices I recommend, and the next section covers each one:

1. Use IAM roles with OIDC instead of access keys.
2. Grant the provisioning role only the permissions it needs.
3. Keep secrets out of Terraform state.
4. Turn on logging and threat detection before you need them.
5. Encrypt data with AWS KMS keys that your provisioning role cannot use.

## AWS security best practices to implement now

### 1. Use IAM roles with OIDC instead of access keys

On AWS, you should not give HCP Terraform IAM access keys in the first place. The recommended approach is an IAM role that HCP Terraform assumes through OIDC, which HashiCorp calls [dynamic provider credentials](https://developer.hashicorp.com/terraform/cloud-docs/dynamic-provider-credentials/aws-configuration), with conditions on the audience and subject claims.

![IAM role trust policy that allows only the apply phase of one HCP Terraform workspace to assume the role](/assets/images/2026/12/138-hcp-terraform-breach-steps-for-aws-users/138-image-6.png){: width="656" }

This trust policy allows only the apply phase of runs in one workspace to assume the role. Create a second role for the plan phase, with `run_phase:plan` in its trust policy and read-only permissions. Then set `TFC_AWS_PLAN_ROLE_ARN` and `TFC_AWS_APPLY_ROLE_ARN` in the workspace. If you set only `TFC_AWS_RUN_ROLE_ARN`, HCP Terraform uses one role for both phases, and plans fail against this policy.

If you deploy to many accounts from one central role, the central role only needs permission to assume a role in each target account. Each target role trusts the central role and holds the permissions for its own account. This also means a compromised central role reaches every target account.

### 2. Grant the provisioning role only the permissions it needs

In my experience, the role that provisions resources often has the `AdministratorAccess` managed policy attached, and I understand why. It takes fewer iterations to get a deployment working than with a tighter policy. However, anyone who gets that role's credentials then owns the account. To tighten it, use IAM Access Analyzer to [generate a policy](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-generation.html) from up to 90 days of the role's CloudTrail activity. This requires a trail. Then add two guardrails that limit the role even when its policy is too broad:

- A **permissions boundary** on the role, which caps what any policy attached to it can grant. Require every role it creates to carry the same boundary, so it cannot create a more powerful role and use that instead.
- A **service control policy (SCP)** in AWS Organizations that denies `iam:CreateUser`, `iam:CreateAccessKey`, and `iam:CreateLoginProfile` to every principal except a break-glass role. This blocks the new ways back in that Step 3 searches for. SCPs do not apply to the management account, so do not run workloads there.

### 3. Keep secrets out of Terraform state

Terraform 1.10 added ephemeral resources and Terraform 1.11 added write-only arguments. Together they keep values such as database passwords out of state. I covered both in my note, [Eliminate sensitive values from Terraform state using write-only attributes](/2025/12/22/eliminate-sensitive-values-from-terraform-state-using-write-only-attributes/).

### 4. Turn on logging and threat detection before you need them

You can only investigate what you logged before the incident. Hence, check if the following are turned on:

- **An organization trail** that delivers management events from every account and Region to an S3 bucket in a central log archive account. Member accounts cannot modify or delete an organization trail, so an attacker inside one account cannot erase their tracks. CloudTrail delivers your first copy of management events at no charge.
- **Data events on the S3 buckets that hold sensitive data.** Data events cost extra, so limit them to the buckets that matter. Without them, you cannot see who read your data.
- **Amazon GuardDuty**, managed from one delegated administrator account and turned on in every member account and Region. GuardDuty reads CloudTrail management events, VPC Flow Logs, and DNS query logs through its own stream, so it does not need a trail. It charges by the volume it analyzes, so quiet accounts and Regions cost little, and the 30-day free trial shows your estimate before you pay. Turn on protection plans such as S3 Protection only where those workloads run. GuardDuty starts analyzing when you turn it on, so it cannot flag activity from before that.
- **[Route 53 Resolver query logging](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver-query-logs.html)**, which records the DNS lookups your workloads make from your VPCs. Step 3 uses these logs to search for HashiCorp's domains.

### 5. Encrypt data with AWS KMS keys that your provisioning role cannot use

Ask yourself: if an attacker gets your provisioning role, can they read your customer data? With the default encryption on Amazon S3, the answer is usually yes. Since January 2023, S3 encrypts every new object, but in the words of the S3 docs, "As long as you authenticate your request and you have access permissions, there is no difference in the way you access encrypted or unencrypted objects." A provisioning role with `AdministratorAccess` can read your objects unless a bucket policy explicitly denies it.

To add a second lock, encrypt your sensitive buckets with a customer managed AWS KMS key. A caller then needs both `s3:GetObject` and `kms:Decrypt` on that key. The second lock only helps if your provisioning role cannot open it:

- **Allow `kms:Decrypt` only for the application roles that read the data.** Remove the statement in the default key policy that grants access to the account root (`arn:aws:iam::<account-id>:root`). That statement lets any role with `kms:Decrypt` in its IAM policy use the key, and `AdministratorAccess` includes `kms:Decrypt`.
- **Manage the key from a separate security account.** If the same Terraform role that deploys your workload also creates and manages the key, it can add itself to the key policy. Workload accounts can still use a key in another account by its key ARN, but they cannot change its policy. Create one key per workload account, so you can cut off one account without breaking the others.
- **Name a key administrator,** such as your security team's role. Without the account root statement, the key policy is the only thing that grants access, so if no one can manage the key, it becomes unmanageable.

There is a side benefit for your next investigation. Every read of an encrypted object triggers a `kms:Decrypt` call, and CloudTrail logs it as a management event, so you get a record of reads even without S3 data events. With S3 Bucket Keys turned on, you see fewer of these calls, and they show the bucket instead of the object.

## Conclusion

If your organization was impacted, I know these are trying times and I see you. I hope we all come out of this stronger. In this note, I walked through what the HCP Terraform breach means for your AWS accounts: what to do if HashiCorp notified you, what to check if it did not, and the five practices that limit the damage the next time a pipeline is breached. Because it will be.

During these times I am drawn to an article I read over a decade ago and have gone back to once or twice a year since. It's about the German mathematician Carl Jacobi who is credited with the advice "invert, always invert" ([Farnam Street](https://fs.blog/inversion/)). And as Charlie Munger stated, “[Jacobi] knew that it is in the nature of things that many hard problems are best solved when they are addressed backward.” Applied to this incident, instead of asking whether your setup is secure, ask how an attacker holding your provisioning role would reach your data, and what you could not see afterward. Each practice in this note answers part of that question, and none of them depends on HCP Terraform, so they are worth doing even if this incident never touched you.

I hope you learned something from this note. If you have questions or suggestions, feel free to comment or reach out.
