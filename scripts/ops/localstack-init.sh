#!/bin/sh
set -eu
awslocal s3 mb s3://language-learning-development
awslocal sqs create-queue --queue-name grading-dead-letter
awslocal sqs create-queue --queue-name grading --attributes '{"VisibilityTimeout":"120","MessageRetentionPeriod":"86400","RedrivePolicy":"{\"deadLetterTargetArn\":\"arn:aws:sqs:us-east-1:000000000000:grading-dead-letter\",\"maxReceiveCount\":\"5\"}"}'
