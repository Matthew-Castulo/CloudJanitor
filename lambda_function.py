import boto3
import json
from decimal import Decimal
from datetime import datetime, timezone

ec2 = boto3.client("ec2", region_name="us-east-1")
dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
table = dynamodb.Table("CloudJanitor-Results")

# Estimated monthly storage prices per GB
VOLUME_PRICES = {
    "gp2": 0.10,
    "gp3": 0.08,
    "io1": 0.125,
    "io2": 0.125,
    "st1": 0.045,
    "sc1": 0.015,
    "standard": 0.05
}

SNAPSHOT_PRICE = 0.05
SNAPSHOT_AGE_LIMIT = 30


def scan_resources():
    results = []
    stopped_instances = set()
    now = datetime.now(timezone.utc)

    # Find stopped EC2 instances
    paginator = ec2.get_paginator("describe_instances")

    for page in paginator.paginate(
        Filters=[
            {
                "Name": "instance-state-name",
                "Values": ["stopped"]
            }
        ]
    ):
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                instance_id = instance["InstanceId"]
                stopped_instances.add(instance_id)

                results.append({
                    "resource_id": instance_id,
                    "resource_type": "EC2 Instance",
                    "status": "Stopped",
                    "estimated_monthly_cost": 0.0,
                    "recommendation": "Review instance and attached storage"
                })

    # Find unused EBS volumes and volumes on stopped instances
    paginator = ec2.get_paginator("describe_volumes")

    for page in paginator.paginate():
        for volume in page["Volumes"]:
            attached_to_stopped = any(
                attachment.get("InstanceId") in stopped_instances
                for attachment in volume["Attachments"]
            )

            if volume["State"] == "available" or attached_to_stopped:
                size = volume["Size"]
                volume_type = volume["VolumeType"]
                price = VOLUME_PRICES.get(volume_type)

                cost = round(size * price, 2) if price is not None else None

                status = (
                    "Unattached"
                    if volume["State"] == "available"
                    else "Attached to stopped instance"
                )

                results.append({
                    "resource_id": volume["VolumeId"],
                    "resource_type": "EBS Volume",
                    "status": status,
                    "size_gb": size,
                    "estimated_monthly_cost": cost,
                    "recommendation": "Review storage before deleting"
                })

    # Find snapshots older than 30 days
    paginator = ec2.get_paginator("describe_snapshots")

    for page in paginator.paginate(OwnerIds=["self"]):
        for snapshot in page["Snapshots"]:
            age = (now - snapshot["StartTime"]).days

            if age >= SNAPSHOT_AGE_LIMIT:
                size = snapshot["VolumeSize"]
                cost = round(size * SNAPSHOT_PRICE, 2)

                results.append({
                    "resource_id": snapshot["SnapshotId"],
                    "resource_type": "EBS Snapshot",
                    "status": "Older than 30 days",
                    "age_days": age,
                    "size_gb": size,
                    "estimated_monthly_cost": cost,
                    "recommendation": "Review backup before deleting"
                })

    return results


def lambda_handler(event, context):
    results = scan_resources()
    scan_time = datetime.now(timezone.utc).isoformat()

    # Save current results to DynamoDB
    current_ids = set()

    for resource in results:
        resource["scan_time"] = scan_time
        current_ids.add(resource["resource_id"])

        item = json.loads(
            json.dumps(resource),
            parse_float=Decimal
        )

        table.put_item(Item=item)

    # Remove outdated findings from DynamoDB
    paginator = table.meta.client.get_paginator("scan")

    for page in paginator.paginate(
        TableName=table.name,
        ProjectionExpression="resource_id"
    ):
        for item in page["Items"]:
            if item["resource_id"] not in current_ids:
                table.delete_item(
                    Key={"resource_id": item["resource_id"]}
                )

    total_cost = round(
        sum(
            item["estimated_monthly_cost"]
            for item in results
            if item["estimated_monthly_cost"] is not None
        ),
        2
    )

    response = {
        "message": "CloudJanitor scan completed",
        "region": "us-east-1",
        "scan_time": scan_time,
        "resources_found": len(results),
        "estimated_monthly_cost": total_cost,
        "resources": results
    }

    print(json.dumps(response))

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(response)
    }
