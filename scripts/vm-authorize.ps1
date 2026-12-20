# 개발용 VM에 이 PC의 SSH 키를 등록하고, 해당 사용자의 sudo를 비밀번호 없이 허용한다.
# 사용자가 직접 실행해 VM 비밀번호를 입력한다 (SSH 접속 1번 + sudo 1번).
param(
    [Parameter(Mandatory = $true)][string]$User,
    [string]$VmHost = "100.100.100.101"
)
$pub = (Get-Content "$env:USERPROFILE\.ssh\live_commerce_vm.pub" -Raw).Trim()
$remote = "mkdir -p ~/.ssh && grep -qxF '$pub' ~/.ssh/authorized_keys 2>/dev/null || echo '$pub' >> ~/.ssh/authorized_keys; " +
          "chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys && " +
          "echo `$USER' ALL=(ALL) NOPASSWD:ALL' | sudo tee /etc/sudoers.d/90-live-commerce >/dev/null && " +
          "sudo chmod 440 /etc/sudoers.d/90-live-commerce && echo VM-AUTHORIZE-OK"
ssh -t "$User@$VmHost" $remote
