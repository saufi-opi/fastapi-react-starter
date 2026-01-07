import { Pencil } from "lucide-react"
import { useNavigate } from "@tanstack/react-router"

import type { EmailTemplatePublic } from "@/client"
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"

interface EditEmailTemplateProps {
  template: EmailTemplatePublic
  onSuccess: () => void
}

const EditEmailTemplate = ({ template, onSuccess }: EditEmailTemplateProps) => {
  const navigate = useNavigate()

  const handleEdit = () => {
    navigate({ to: `/admin/emails/templates/${template.id}` })
    onSuccess()
  }

  return (
    <DropdownMenuItem onClick={handleEdit}>
      <Pencil />
      Edit Template
    </DropdownMenuItem>
  )
}

export default EditEmailTemplate
