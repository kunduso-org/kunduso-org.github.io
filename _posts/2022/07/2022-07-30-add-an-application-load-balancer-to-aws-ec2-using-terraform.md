---
title: "Add an application load balancer to Amazon EC2 using Terraform"
date: 2022-07-30 14:15:14 +0000
categories:
  - "AWS"
  - "IaC"
  - "Terraform"
tags:
  - "Amazon EC2"
  - "Amazon EC2 userdata"
  - "IaC"
  - "load balancer"
  - "Terraform"
image: /assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-1-1.png
---

A highly available application has a higher chance of attracting customers because they are assured of consistency in service. **Load balancing** is a cost-effective way to increase an application's availability. In this note, I describe the steps to **add an application load balancer to three Amazon EC2 instances hosted in three public subnets in different availability zones** in a region using Terraform. If you want to create the same infrastructure but host the EC2 instances in three separate **private subnets**, check out this note  -[attach an application load balancer to Amazon EC2 instances in a private subnet.](/2023/07/26/attach-an-application-load-balancer-to-amazon-ec2-instances-in-a-private-subnet/)

<!--more-->You may read about application load balancing at [AWS-Docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html). In this use case, I used concepts related to elastic load balancing, Amazon EC2, and Amazon VPC. In addition, I used Terraform to create and manage all the underlying resources to simplify my effort.

In my previous note ([create-a-web-server-on-amazon-ec2-instance-using-terraform-and-user-data](/2022/07/11/create-a-web-server-on-aws-ec2-instance-using-terraform-and-user-data/)), I described three Amazon EC2 instances hosting a static web page and displaying that when someone requested the public DNS hostname of the EC2 instances. Each EC2 instance had its own specific public DNS hostname. If an EC2 instance were deleted or was unavailable, the request to that particular DNS hostname would be denied. Placing a load balancer in front of the EC2 instances ensures that the application is not unavailable if a few EC2 instances go down.

If you are new to load balancing, I'd recommend this [wiki page](https://en.wikipedia.org/wiki/Load_balancing_(computing)). In AWS, load balancing is supported via Elastic Load Balancing, which, per [AWS-Docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/what-is-load-balancing.html), automatically distributes your incoming traffic across multiple targets, such as EC2 instances, containers, and IP addresses, in one or more Availability Zones. Elastic Load Balancing supports the following load balancers: Application Load Balancers, Network Load Balancers, Gateway Load Balancers, and Classic Load Balancers.

I borrowed heavily from the concepts described in my previous note and built upon the available code. Previously, I used Terraform to provision an AWS VPC, subnets, route table, internet gateway, EC2 instance, etc. You may read about that at  [-create a web server](/2022/07/11/create-a-web-server-on-aws-ec2-instance-using-terraform-and-user-data/). In this use case, I added an application load balancer too. To demonstrate how an application load balancer works, I hosted a static web page on three EC2 instances in three different availability zones that listed some specific info related to the EC2 -private IP address and availability zone. **On each refresh of the load balancer DNS name, the request is routed to a different EC2 instance.**

If you have the underlying VPC, subnets, security group, and EC2 instances ready like I had, you may add a load balancer to the stack in a five-step process. **Here's the link to my [Github repository](https://github.com/kunduso/add-aws-elb-ec2-terraform) with the complete code**.

**Note:** In 2023, I automated this process using **GitHub Actions**. After going through all the steps in this note, if you want to learn how to automate the process, head over to [ci-cd-with-terraform-and-github-actions](/2023/03/07/ci-cd-with-terraform-and-github-actions-to-deploy-to-aws/).

### Step 1: Create an Amazon S3 bucket for load balancer access logs

Per [AWS-Docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-access-logs.html), access logs contain detailed information about requests sent to the load balancer. Each log contains information such as the time the request was received, the client's IP address, latencies, request paths, and server responses. You can use these access logs to analyze traffic patterns and troubleshoot issues.

Following the steps outlined at [enable-access-logging](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/enable-access-logging.html), I created the S3 bucket, enabled server-side encryption, and attached a permissions policy. Amazon S3-managed keys (SSE-S3) are the only server-side encryption option supported.

![65.Image-7](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-7.png){: width="633" }

Please pay special attention to the policy since it depends on the region where the resources are created.

### Step 2: Create a target group

Per [AWS-Docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html), a target group is used to route requests to one or more registered targets. I specified the port and protocol that this target group was listening to.

![65.Image-2](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-2.png){: width="762" }

### Step 3: Attach the target group to the AWS instances

In this step, I attached the `aws_lb_target_group` to the three Amazon EC2 instances and specified the port number on which traffic would be routed.

![65.Image-3](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-3.png){: width="823" }

### Step 4: Create the load balancer

Then I created the load balancer, enabled access logging, and attached a security group and a set of public subnets.

![65.Image-5](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-5-2.png){: width="617" }

### Step 5: Create a listener

Finally, I attached the load balancer to the target group. Per [AWS-Docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-listeners.html), a listener is a process that checks for connection requests using the protocol and port that you configure. The rules that you define for a listener determine how the load balancer routes requests to its registered targets.

![65.Image-4](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-4.png){: width="712" }

With all the above code, I ran the usual Terraform commands `terraform apply` (after initializing the repository). And after Terraform provisioned the resources, I received the message below. That is due to the specification in the output block (in the `output.tf` file).

![65.Image-6](/assets/images/2022/07/65-add-an-application-load-balancer-to-aws-ec2-using-terraform/65.image-6.png){: width="512" }

**This is the load balancer DNS name.** I typed that on my web browser, and the request was randomly routed to one of the EC2 instances' `index.html` page. The request was routed to a different EC2 instance with each web browser refresh. And that is how an application load balancer works. Other concepts are at play, like health checks and session stickiness, which I will discuss in a subsequent post.

If you followed this note, I hope you found something useful. So go ahead and fork the [git repository](https://github.com/kunduso/add-aws-elb-ec2-terraform) and give it a try. Let me know if you have any questions or suggestions.

*Please note that I did not discuss the security aspect of managing the secret and access keys in this note. I am comfortable storing the values in the terraform in two methods - terraform.tfvars file OR passing them through the command line with terraform command. You can decide which option is secure and manageable depending on your use case and security posture.*
