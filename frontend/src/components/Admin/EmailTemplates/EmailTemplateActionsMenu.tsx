import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { EmailTemplatePublic } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import EditEmailTemplate from "./EditEmailTemplate"
import TestSendDialog from "./TestSendDialog"
import DeleteEmailTemplate from "./DeleteEmailTemplate"

interface EmailTemplateActionsMenuProps {
  template: EmailTemplatePublic
}

export const EmailTemplateActionsMenu = ({
  template,
}: EmailTemplateActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <EditEmailTemplate template={template} onSuccess={() => setOpen(false)} />
        <TestSendDialog template={template} onSuccess={() => setOpen(false)} />
        <DeleteEmailTemplate
          template={template}
          onSuccess={() => setOpen(false)}
        />
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
