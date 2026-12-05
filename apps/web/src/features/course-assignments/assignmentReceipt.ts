import { readWorkspaceValue } from '@/lib/browserWorkspaceStorage';

export interface AssignmentReceipt {
  userIds: string[];
  createdUserIds: string[];
  personalLink: boolean;
  response: 'waiting' | 'received' | 'uncertain';
}

export function readAssignmentReceipt(key: string | null): AssignmentReceipt | null {
  const value = readWorkspaceValue(key) as Partial<AssignmentReceipt> | null;
  if (!value || !Array.isArray(value.userIds) || value.userIds.length === 0
    || !value.userIds.every(id => typeof id === 'string')
    || !Array.isArray(value.createdUserIds) || !value.createdUserIds.every(id => typeof id === 'string')
    || typeof value.personalLink !== 'boolean'
    || (value.response !== 'waiting' && value.response !== 'received' && value.response !== 'uncertain')) return null;
  return { userIds: value.userIds, createdUserIds: value.createdUserIds, personalLink: value.personalLink, response: value.response };
}

export const receiptCopy = {
  ru: {
    title: 'Итог назначения', check: 'Проверить результат', close: 'Закрыть итог',
    created: 'Назначен', existing: 'Уже было назначено', confirmed: 'Назначение подтверждено',
    unassigned: 'Назначение не создано', checking: 'Проверяем текущие назначения…',
    uncertain: 'Назначение пока не найдено', readFailed: 'Не удалось проверить текущие назначения.',
    noResponse: 'Ответ на назначение не получен. Сверяем записи сотрудников.',
    tryLater: 'Если назначение ещё обрабатывается, проверьте результат снова.',
    activation: 'Нужна активация кабинета', personalLink: 'Доступ по ссылке и PIN',
    recoverLink: 'Ссылка или PIN не отобразились. Откройте текущие назначения, чтобы проверить доступ.',
    notificationUnknown: 'Статус письма пока недоступен', journal: 'Открыть в журнале',
  },
  kk: {
    title: 'Тағайындау нәтижесі', check: 'Нәтижені тексеру', close: 'Нәтижені жабу',
    created: 'Тағайындалды', existing: 'Бұрын тағайындалған', confirmed: 'Тағайындау расталды',
    unassigned: 'Тағайындау жасалмады', checking: 'Ағымдағы тағайындаулар тексеріліп жатыр…',
    uncertain: 'Тағайындау әзірге табылмады', readFailed: 'Ағымдағы тағайындауларды тексеру мүмкін болмады.',
    noResponse: 'Тағайындауға жауап алынбады. Қызметкерлердің жазбалары тексеріледі.',
    tryLater: 'Тағайындау әлі өңделіп жатса, нәтижені қайта тексеріңіз.',
    activation: 'Кабинетті белсендіру керек', personalLink: 'Сілтеме және PIN арқылы кіру',
    recoverLink: 'Сілтеме немесе PIN көрсетілмеді. Қолжетімділікті ағымдағы тағайындаулардан тексеріңіз.',
    notificationUnknown: 'Хаттың күйі әзірге белгісіз', journal: 'Журналда ашу',
  },
  en: {
    title: 'Assignment results', check: 'Check results', close: 'Close results',
    created: 'Assigned', existing: 'Already assigned', confirmed: 'Assignment confirmed',
    unassigned: 'Assignment was not created', checking: 'Checking current assignments…',
    uncertain: 'Assignment has not been found yet', readFailed: 'Could not check current assignments.',
    noResponse: 'The assignment response was interrupted. Checking employee records.',
    tryLater: 'If the assignment is still being processed, check again.',
    activation: 'Account activation needed', personalLink: 'Access by link and PIN',
    recoverLink: 'The link or PIN did not appear. Open current assignments to check access.',
    notificationUnknown: 'Email status is unavailable', journal: 'Open in training log',
  },
};
