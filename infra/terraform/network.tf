resource "aws_vpc" "main" {

  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

}
resource "aws_subnet" "private" {

  count                   = 2
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, count.index)
  availability_zone       = data.aws_availability_zones.available.names[count.index]
  map_public_ip_on_launch = false

}
resource "aws_subnet" "public_egress" {

  count                   = var.provider_egress_enabled ? 1 : 0
  vpc_id                  = aws_vpc.main.id
  cidr_block              = cidrsubnet(var.vpc_cidr, 8, 200)
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = false

}
resource "aws_internet_gateway" "egress" {
  count  = var.provider_egress_enabled ? 1 : 0
  vpc_id = aws_vpc.main.id
}
resource "aws_eip" "nat" {
  count  = var.provider_egress_enabled ? 1 : 0
  domain = "vpc"
}
resource "aws_nat_gateway" "provider" {

  count         = var.provider_egress_enabled ? 1 : 0
  allocation_id = aws_eip.nat[0].id
  subnet_id     = aws_subnet.public_egress[0].id
  depends_on    = [aws_internet_gateway.egress]

}
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id
}
resource "aws_route" "provider" {

  count                  = var.provider_egress_enabled ? 1 : 0
  route_table_id         = aws_route_table.private.id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = aws_nat_gateway.provider[0].id

}
resource "aws_route_table_association" "private" {

  count          = 2
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private.id

}
resource "aws_route_table" "egress" {
  count  = var.provider_egress_enabled ? 1 : 0
  vpc_id = aws_vpc.main.id
}
resource "aws_route" "internet" {

  count                  = var.provider_egress_enabled ? 1 : 0
  route_table_id         = aws_route_table.egress[0].id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.egress[0].id

}
resource "aws_route_table_association" "egress" {

  count          = var.provider_egress_enabled ? 1 : 0
  subnet_id      = aws_subnet.public_egress[0].id
  route_table_id = aws_route_table.egress[0].id

}
resource "aws_security_group" "tasks" {
  name   = "${local.name}-tasks"
  vpc_id = aws_vpc.main.id
}
resource "aws_security_group" "endpoints" {
  name   = "${local.name}-endpoints"
  vpc_id = aws_vpc.main.id
}
resource "aws_security_group" "load_balancer" {
  name   = "${local.name}-internal-lb"
  vpc_id = aws_vpc.main.id
}
resource "aws_security_group" "database" {
  name   = "${local.name}-postgres"
  vpc_id = aws_vpc.main.id
}
resource "aws_vpc_security_group_ingress_rule" "api" {

  security_group_id            = aws_security_group.tasks.id
  referenced_security_group_id = aws_security_group.load_balancer.id
  from_port                    = 8000
  to_port                      = 8000
  ip_protocol                  = "tcp"

}
resource "aws_vpc_security_group_ingress_rule" "https" {

  for_each          = toset(var.private_access_cidrs)
  security_group_id = aws_security_group.load_balancer.id
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"

}
resource "aws_vpc_security_group_egress_rule" "load_balancer" {

  security_group_id            = aws_security_group.load_balancer.id
  referenced_security_group_id = aws_security_group.tasks.id
  from_port                    = 8000
  to_port                      = 8000
  ip_protocol                  = "tcp"

}
resource "aws_vpc_security_group_ingress_rule" "endpoints" {

  security_group_id            = aws_security_group.endpoints.id
  referenced_security_group_id = aws_security_group.tasks.id
  from_port                    = 443
  to_port                      = 443
  ip_protocol                  = "tcp"

}
resource "aws_vpc_security_group_ingress_rule" "database" {

  security_group_id            = aws_security_group.database.id
  referenced_security_group_id = aws_security_group.tasks.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"

}
resource "aws_vpc_security_group_egress_rule" "database" {

  security_group_id            = aws_security_group.tasks.id
  referenced_security_group_id = aws_security_group.database.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"

}
resource "aws_vpc_security_group_egress_rule" "https" {

  security_group_id = aws_security_group.tasks.id
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"

}
resource "aws_vpc_endpoint" "interface" {

  for_each            = toset(["ecr.api", "ecr.dkr", "logs", "secretsmanager", "sqs", "ssm"])
  vpc_id              = aws_vpc.main.id
  service_name        = "com.amazonaws.${var.region}.${each.value}"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = aws_subnet.private[*].id
  private_dns_enabled = true
  security_group_ids  = [aws_security_group.endpoints.id]

}
resource "aws_vpc_endpoint" "s3" {

  vpc_id          = aws_vpc.main.id
  service_name    = "com.amazonaws.${var.region}.s3"
  route_table_ids = [aws_route_table.private.id]

}
