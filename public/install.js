const installButton = document.querySelector('#install')
const standalone = matchMedia('(display-mode: standalone)')
let promptEvent

function refreshInstallButton() {
  installButton.hidden = standalone.matches || !!navigator.standalone
}
refreshInstallButton()
standalone.addEventListener('change', refreshInstallButton)
window.addEventListener('beforeinstallprompt', event => {
  event.preventDefault()
  promptEvent = event
})
window.addEventListener('appinstalled', () => {
  promptEvent = null
  installButton.hidden = true
  document.querySelector('#guide').close()
})

installButton.onclick = async () => {
  if (promptEvent) {
    const event = promptEvent
    promptEvent = null
    try {
      await event.prompt()
      return
    } catch {
      // The browser can withdraw its prompt. Fall back to menu instructions.
    }
  }
  const apple = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
    (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
  document.querySelector('#instructions').textContent = apple
    ? 'Safari에서 공유 버튼을 누르고 ‘홈 화면에 추가’를 선택하세요. ‘웹 앱으로 열기’가 보이면 켠 다음 ‘추가’를 누르세요.'
    : /Android/.test(navigator.userAgent)
      ? 'Chrome의 ⋮ 메뉴에서 ‘홈 화면에 추가’를 누르고 ‘설치’를 선택하세요. 설치 항목이 없으면 ‘바로가기 만들기’로 홈 화면에 추가할 수 있어요.'
      : 'Chrome이나 Edge에서 주소창의 설치 아이콘 또는 브라우저 메뉴의 앱 설치 항목을 선택하세요. Mac의 Safari에서는 파일 메뉴에서 ‘Dock에 추가’를 선택하세요.'
  document.querySelector('#guide').showModal()
}

if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('./sw.js').catch(error => {
    console.warn('오프라인 저장을 시작하지 못했습니다.', error)
  })
}
