permit(principal is Credential, action == Action::"probe", resource == File::"notes:7")
when { (resource.family == "F" && principal.age < 60) ||
       (resource.family == "R" && principal.epoch == 2 && principal.aud.contains("notes:7")) };
permit(principal is Credential, action == Action::"read", resource == File::"notes:7")
when { principal.granted && resource.cut == false &&
       ((resource.family == "F" && principal.age < 120) ||
        (resource.family == "R" && principal.epoch >= 1 && principal.aud.contains("common"))) };
permit(principal is Credential, action == Action::"read", resource == File::"notes:7")
when { principal.granted && resource.cut &&
       ((resource.family == "F" && principal.age < 60) ||
        (resource.family == "R" && principal.epoch == 2 && principal.aud.contains("notes:7"))) };
