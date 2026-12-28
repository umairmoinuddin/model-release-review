terraform {
  required_version = ">= 1.6"
}
locals {
  services = ["router", "gateway"]
  resources = concat(
    [for name in local.services : {
      apiVersion = "v1"
      kind = "Service"
      metadata = {name=name}
      spec = { selector={app=name}, ports=[{port=8080,targetPort=8080}] }
    }],
    [for name in local.services : {
      apiVersion = "apps/v1"
      kind = "Deployment"
      metadata = {name=name}
      spec = {
        replicas=1
        selector={matchLabels={app=name}}
        template={
          metadata={labels={app=name}}
          spec={
            automountServiceAccountToken=false
            containers=[{
              name=name
              image="lab:${name=="router"?"stable":"gateway"}"
              imagePullPolicy="Never"
              securityContext={runAsNonRoot=true,readOnlyRootFilesystem=true,allowPrivilegeEscalation=false,capabilities={drop=["ALL"]}}
              resources={requests={cpu="50m",memory="32Mi"},limits={cpu="500m",memory="128Mi"}}
              readinessProbe={httpGet={path="/health",port=8080},periodSeconds=2}
              env=concat([{name="SERVICE_KEY",valueFrom={secretKeyRef={name="keys",key=name}}}],name=="gateway"?[{name="ROUTER_KEY",valueFrom={secretKeyRef={name="keys",key="router"}}}]:[])
            }]
          }
        }
      }
    }]
  )
}
resource "terraform_data" "lab" {
  input = jsonencode({apiVersion="v1",kind="List",items=local.resources})
  provisioner "local-exec" {
    environment = {MANIFEST=self.input}
    command = "printf '%s' \"$MANIFEST\" | kubectl --context=kind-routing-lab apply -f -"
  }
}
