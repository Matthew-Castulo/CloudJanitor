# CloudJanitor

CS 446 – Cloud Computing Final Project
Developer: Matthew Castulo

## Project Overview

CloudJanitor is a serverless AWS application that identifies unused cloud resources and estimates their monthly costs. It helps users review resources that may be causing unnecessary AWS charges.

## Features

- Detects stopped EC2 instances.
- Detects unattached EBS volumes.
- Detects EBS volumes attached to stopped instances.
- Detects EBS snapshots that are at least 30 days old.
- Calculates estimated monthly storage costs.
- Stores scan results in DynamoDB.
- Provides secure user authentication.
- Supports manual and scheduled scans.
- Displays resource information through a web dashboard.
- Provides recommendations without automatically deleting resources.

## AWS Services Used

- AWS Lambda: Resource scanning and cost calculations.
- Amazon EC2 and EBS: Resource information.
- Amazon DynamoDB: Storage of scan results.
- Amazon API Gateway: Communication between the website and Lambda.
- Amazon Cognito: User authentication.
- Amazon S3: Website file storage.
- Amazon CloudFront: HTTPS website delivery.
- Amazon EventBridge: Daily scanning schedule.
- Amazon CloudWatch: Execution logs and monitoring.
- AWS IAM: Service permissions and access control.

## Repository Files

- lambda_function.py: Backend scanning and cost estimation code.
- index.html: Website dashboard and authentication code.
- README.md: Project documentation.

## System Architecture

Users access the website through CloudFront and sign in using Amazon Cognito. API Gateway receives authorized scan requests and invokes the Lambda function. Lambda scans AWS resources, calculates estimated costs, and stores the results in DynamoDB. EventBridge schedules daily scans, while CloudWatch records execution logs.

## Setup Instructions

1. Create a DynamoDB table named CloudJanitor-Results with resource_id as a String partition key and on-demand capacity.
2. Create a Python Lambda function in us-east-1.
3. Upload the lambda_function.py source code.
4. Configure Lambda with 128 MB of memory.
5. Configure IAM permissions for reading EC2 resources, accessing the DynamoDB table, and writing CloudWatch logs.
6. Create an HTTP API Gateway with a POST /scan route connected to Lambda.
7. Configure an Amazon Cognito user pool and public app client using authorization code flow with PKCE.
8. Configure a JWT authorizer for the API Gateway scan endpoint.
9. Create an S3 bucket and CloudFront distribution for website hosting.
10. Replace the four AWS configuration placeholders in index.html with your own Cognito domain, client ID, CloudFront URL, and API Gateway URL.
11. Configure the Cognito callback and logout URLs to match the CloudFront URL.
12. Configure API Gateway CORS to allow requests from the CloudFront website.
13. Upload the configured index.html file to S3.
14. Configure EventBridge to invoke Lambda once per day.

## Testing Instructions

1. Sign in to the CloudJanitor website.
2. Click Scan AWS Resources.
3. Review the detected resources and estimated monthly costs.
4. Check DynamoDB to confirm that scan results were stored.
5. Review CloudWatch logs to confirm successful execution.
6. Send a request to the API without an authentication token and confirm that access is denied.

## Experiment Results

Two conditions were tested using three runs per condition.

| Measurement | Condition A | Condition B |
|---|---:|---:|
| Unattached EBS volumes | 0 | 1 |
| Total runs | 3 | 3 |
| Detection accuracy | 100% | 100% |
| Estimated monthly cost | $0.00 | $0.08 |
| Average duration | 713.02 ms | 405.45 ms |
| p50 duration | 937.45 ms | 243.96 ms |
| p95 duration | 1006.65 ms | 680.66 ms |

CloudJanitor correctly detected the expected number of resources and estimated costs in all six runs.

## Limitations

The experiment tested unattached EBS volumes in one AWS region. Only three runs were completed for each condition. Lambda cold starts may have affected execution durations. Storage costs are estimates based on configured rates and may differ from actual AWS charges. Snapshot estimates do not account for incremental snapshot storage, and additional storage charges may not be included.

## Cost Management

CloudJanitor uses serverless AWS services to reduce operating costs. Lambda runs when requested or scheduled, DynamoDB uses on-demand capacity, and the website does not require a dedicated server.

## Resource Cleanup

After the final demonstration:

1. Disable and delete the EventBridge schedule.
2. Delete the EBS volumes created for testing.
3. Delete the API Gateway and Lambda function.
4. Delete the DynamoDB table.
5. Delete the Cognito user pool.
6. Disable and delete the CloudFront distribution.
7. Empty and delete the S3 bucket.
8. Delete the project-specific CloudWatch log group.
9. Delete project-specific IAM roles and policies.
10. Review the AWS console and billing dashboard for remaining resources.

## Security

AWS credentials, passwords, and authentication tokens are not included in this repository. The website configuration values have been replaced with placeholders. Users must configure their own AWS resources before deploying the application.

## AI-Use Disclosure

ChatGPT was used to assist with AWS configuration, code development, troubleshooting, experiment planning, data analysis, and documentation. AWS configuration, application testing, and experiment data collection were performed by the developer.
