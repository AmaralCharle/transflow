export const APP_NAME = 'TransFlow';
export const APP_TITLE = 'TransFlow - Gerenciamento de Corridas Urbanas';
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const PAYMENT_METHODS = [
  { id: 'digitalcoin', label: 'DigitalCoin', color: 'bg-blue-100 text-blue-800' },
  { id: 'card', label: 'Cartão', color: 'bg-green-100 text-green-800' },
  { id: 'cash', label: 'Dinheiro', color: 'bg-amber-100 text-amber-800' },
];

export const RIDE_STATUS = {
  COMPLETED: 'Concluída',
  IN_PROGRESS: 'Em Progresso',
  PENDING: 'Pendente',
  CANCELLED: 'Cancelada',
};

export const MOCK_DRIVERS = [
  { nome: 'Carla Santos', saldo: 1250.50, nota: 4.8, corridas: 145 },
  { nome: 'João Oliveira', saldo: 890.25, nota: 4.6, corridas: 98 },
  { nome: 'Maria Silva', saldo: 1050.00, nota: 4.9, corridas: 167 },
];

export const MOCK_RIDES = [
  {
    id: '1',
    passageiro: 'João Silva',
    motorista: 'Carla Santos',
    origem: 'Centro',
    destino: 'Inoã',
    valor: 35.50,
    pagamento: 'DigitalCoin',
    status: 'Concluída',
  },
  {
    id: '2',
    passageiro: 'Maria Costa',
    motorista: 'João Oliveira',
    origem: 'Aeroporto',
    destino: 'Zona Sul',
    valor: 52.00,
    pagamento: 'Cartão',
    status: 'Em Progresso',
  },
  {
    id: '3',
    passageiro: 'Pedro Gomes',
    motorista: 'Maria Silva',
    origem: 'Estação',
    destino: 'Centro',
    valor: 28.75,
    pagamento: 'Dinheiro',
    status: 'Concluída',
  },
];
