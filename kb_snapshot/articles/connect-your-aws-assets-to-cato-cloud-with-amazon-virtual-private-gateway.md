---
title: "Connect your AWS assets to Cato Cloud with Amazon Virtual Private Gateway"
slug: "connect-your-aws-assets-to-cato-cloud-with-amazon-virtual-private-gateway"
tags: ["Networking"]
updated: 2026-06-22T09:21:18Z
published: 2026-06-22T09:21:18Z
canonical: "knowledge.catonetworks.com/connect-your-aws-assets-to-cato-cloud-with-amazon-virtual-private-gateway"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Connect your AWS assets to Cato Cloud with Amazon Virtual Private Gateway

This article describes how to connect to AWS using a single non-redundant VPN connection. Though it's quick and simple, for production environments, we recommend you use dual tunnels with BGP for maximum redundancy.

This article covers the goal of connecting your AWS assets to Cato Cloud with Amazon Virtual Private Gateway for a single VPN connection with **static routes**.

| ![1.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248104984221.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=VwcczHlA788nEQTR4F8RxQfcxbMY%2BW2IFm6jQaqgCBo%3D) |
| --- |

**Amazon Terminology:**

**Virtual Private Gateway**

A **virtual private gateway** is the VPN endpoint on the Amazon side of the VPN connection.

**Customer Gateway**

A **customer gateway** is a physical device or software application on your side of the VPN connection. When you create a VPN connection, the VPN tunnel comes up when traffic is generated from your side of the VPN connection. The virtual private gateway is not the initiator; your customer gateway must initiate the tunnels. For more info about[Amazon VPG (Virtual Private Gateway)](http://docs.aws.amazon.com/AmazonVPC/latest/UserGuide/VPC_VPN.html%C2%A0)

**Step-by-Step configuration guide:**

Let's say we have a working service (VPC, public subnet, Internet Gateway, etc.) on AWS under VPC 'Hen-GAOC-VPC' and we want to connect it through Cato Cloud. **NOTE**: If you do not have a VPC, you would need to create one first.

- Select the region where you would like the VPC to be created. Then, click on VPC and create a VPC. ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/27324663249693.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=HHP4VM2s2jxcHNHpVbuzsQeJsNV94GDNORhuIL5oP9c%3D)

1) In the Cato Management Application, go to **Network > IP Allocation** and either setup a new IP closest to the location of the AWS asset (you may also use an existing IP if already assigned). In this example, we've assigned another IP in Singapore (Remember to click on **Save** after the IP allocation):

| ![360001837098-mceclip1.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248127662365.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=%2B4955VEg3EXZ5bAvTIWhYdCuG4uSMQblRillk4P2LTo%3D) |
| --- |

2) In AWS, navigate to **VPC > Virtual Private Network (VPN) > Customer Gateways** and create a Customer Gateway:

- Name it as "Cato" + Cato IP location
- IP address (enter the IP address which was assigned in the previous IP allocation section)

| ![360001750917-mceclip2.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248084647709.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=FCspFw7mOtZXnTYQyDqZTPpl8WbLnJFC68HB1t2sVFU%3D) |
| --- |

3) Navigate to **VPC > Virtual Private Network (VPN) > Virtual Private Gateways**, create a Virtual Private Gateway and attach it to the VPC:

| ![360001837318-mceclip3.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248127887773.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=FErMU6Wu1%2BGCZMZDtq7UitQ4xpaGCDZYUsrGnHcYYN0%3D) |
| --- |

| ![360001837338-mceclip4.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248101739293.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=o2l1M7R4XUdwfjYb9j5gwPrvJ%2F%2FyWt1OqeCkhV8%2FZOM%3D) |
| --- |

| ![360001837358-mceclip5.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248105518237.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=ixDmlb6nwo47XNpZQkahwmeeYfW4hS0nPMGl7DAfMjc%3D) |
| --- |

4) Navigate to **VPC > Virtual Private Network (VPN) > Site-to-Site VPN Connections** and create a VPN Connection:

- Choose the Virtual Private Gateway which was created in section 3
- Choose the Customer Gateway which was created in section 2
- Set the Routing Options to "Static"
- In the Static IP Prefixes section, set the network behind the Customer Gateway, aka Cato (in the following example we are traversing all the traffic via Cato - common use case)
- Tunnel options can be left blank (automatically generated by Amazon)

| ![360001751137-mceclip6.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248128215453.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=NE0Bf1YQ6EjafQbCZCcgLI4zqSgt6XQVmpBsnK02xoU%3D) |
| --- |

5) Choose the **VPN Connection** we've just created and click on **Download Configuration:**

- Choose vendor "Generic"
- Download the configuration

| ![360001751357-mceclip8.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248120325533.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=TmYo8JRc4IZwjVVbue864A5J1TEj7hT2sTb%2FCo1bm5E%3D) |
| --- |

6) Open the configuration file and search for **pre-shared key** (we will need it soon):

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/27324684177053.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=W3%2Bgg8qicV5NbJYIzXt9uLx%2BZH64N4TCcoJP5qKEt9Q%3D)

7) Navigate to **VPC >Virtual Private Network (VPN) > Site-to-Site VPN Connections**. Once the State is **Available**, check the **Tunnel details** in the lower lefthand corner of the page, and copy the **Outside IP address** of the Amazon Tunnel 1.

| ![360001840538-mceclip11.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248105885469.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=FQBwadCbZnNBkNRFlGGv6EZ0tieAPqoUy8o4Po5qWmc%3D) |
| --- |

8) In the Cato Management Application, go to **Network > Sites** and click **New** :

- Choose the site type
- Under **Connection Type**, choose **IPsec IKEv1 (Cato-Initiated)**
- Select the relevant country
- Configure the relevant AWS VPC range in Native Range

![360001840738-mceclip12.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248135687709.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=gQvwTMj1J4zWndW3G359xAYuQY2r4RkHRfBpCLPCc9M%3D)

9) Once the site created, scroll down to the **IPsec** section:

- Service Type: "AWS"
- Set the Primary Source IP to the IP which we allocated before
- Set the Primary Destination IP to the IP picked from section 7
- Set the password which was picked from section 6 **Note:** For IKEv2 tunnels, it is recommended to configure multiple active tunnels. For more information see [Configuring IPsec IKEv2 Sites](/v1/docs/configuring-ipsec-ikev2-sites).

| ![360001821057-mceclip0.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248106048541.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=xkErzAePHoR7AqkX3Goxl0hNrBPRA3fFex6tHQ0qHBA%3D) |
| --- |

10) **Save** and scroll up to **Show connection details (Top right corner)**

- The **Status** should show **Connected**.

11) In AWS, navigate to **VPC > Route Tables.** Choose VPC's Route Table, Route Propagation:

- Edit the existing entry, enable Propagation, and save

![360001912858-mceclip4.png](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/24248135818269.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A02%3A49Z&se=2026-12-01T11%3A02%3A49Z&sr=b&sp=r&sig=Tf7cbG4opasQeEv%2FfyuO0HW%2BE2BUUV5dWrD6dc1m3as%3D)

12) On the same **Route Table**, go to **Routes** and **remove** (if you have) the old Internet gateway 0.0.0.0 entry. This ensures that all the traffic traversed via Cato.
