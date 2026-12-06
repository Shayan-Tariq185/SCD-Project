// Keep controller separate from trusted builds. Setup wizard/security remain enabled.
import jenkins.model.Jenkins
Jenkins.get().setNumExecutors(0)
Jenkins.get().save()
