---
title: "Data Control Rule Doesn't Work on JAR File When Match By Source Code"
slug: "data-control-rule-doesn-t-work-on-jar-file-when-match-by-source-code"
updated: 2026-06-22T09:21:22Z
published: 2026-06-22T09:21:22Z
canonical: "knowledge.catonetworks.com/data-control-rule-doesn-t-work-on-jar-file-when-match-by-source-code"
---

> ## Documentation Index
> Fetch the complete documentation index at: https://knowledge.catonetworks.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Data Control Rule Doesn't Work on JAR File When Match By Source Code

## Issue

Data Control rule doesn't work on .JAR Files when it is configured to match by File Attribute where Content Type is "Source Code".

## Troubleshooting

The following Data Control rule was set up to Block the downloading of files with a Content Type identified as "source_code."

![dlp.jpg](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207613566621.jpeg?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=Mu5rYcPb1mR4W7TPhBYde78OvVOQoa1%2BhBZz56hy3yA%3D)

Next, we proceed to download two .jar files:

1. `java-1.0.jar`
2. `sample.jar`

**Observation**:

The download of `java-1.0.jar` was completed successful.

![successfuldl.jpg](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207588787229.jpeg?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=kELqSPR3ZQvma%2FQ9Q8m6dR2tH0%2BBhUBghU0gC1gq0Zo%3D)

However, the download of `sample.jar` was blocked.

![blocksourcecode.jpg](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207613572381.jpeg?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=qYTzWMwKZqii0oAIp5n%2FEaZxVvlmD2m2iidhGrioSrc%3D)

Why is the same rule treating these two .jar files differently?

## Solution

The reason is because a .jar file can either be a Zip archive or a specialized Java archive (JAR) file. When identified as a Zip archive, the aforementioned rule, configured to match by File Attribute where Content Type is "Source Code", would therefore result in no match. This explains on why the first file, `java-1.0.jar`, was not blocked during the download process.

We can use the `File`command in Linux to find out the content type of the .jar file.

**$ file java-1.0.jar**

![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207433498141.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=3K%2FVl9fRmMU18mlmu%2FQZrBsB7pY0k%2BUA%2F9YguLoZjoY%3D)

**$ file sample.jar**

**![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207426744733.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=DjOjkmp6WqRaKkK2r23NqXK2v9QBvD9qaKFv22fQPIE%3D)**

If the intent is to block all JAR file, regardless of the content type, then the solution would be to include the "Archives" Content-Type to the rule too. Note that this would also match all archives files like cab, tar, zip, gzip, etc. ![](https://cdn.document360.io/81d0367c-2b69-4ba8-b412-1c8f46ce677e/Images/Documentation/13207575615261.png?sv=2026-02-06&spr=https&st=2026-12-01T10%3A23%3A32Z&se=2026-12-01T11%3A23%3A32Z&sr=b&sp=r&sig=Sr5psVdgJrX89f19TuL%2BHIRNNu7%2FVer8CbbWHOYSs5w%3D)
