import { useState } from 'react';
import { Car, Users, DollarSign, TrendingUp, MapPin, LogOut } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '../components/Card';
import { Badge } from '../components/Badge';
import { Button } from '../components/Button';
import { APP_TITLE, MOCK_DRIVERS, MOCK_RIDES } from '../constants';

export default function Home() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [corridas, setCorridas] = useState(MOCK_RIDES);
  const [motoristas] = useState(MOCK_DRIVERS);
  const [novaCorreida, setNovaCorreida] = useState({
    passageiro: '',
    motorista: '',
    origem: '',
    destino: '',
    valor: '',
    pagamento: 'DigitalCoin',
  });

  const totalCorreidas = corridas.length;
  const totalMotoristas = motoristas.length;
  const somaValores = corridas.reduce((acc, c) => acc + c.valor, 0);
  const saldoTotal = motoristas.reduce((acc, m) => acc + m.saldo, 0);

  const handleCriarCorreida = () => {
    if (novaCorreida.passageiro && novaCorreida.motorista && novaCorreida.origem && novaCorreida.destino && novaCorreida.valor) {
      const corrida = {
        id: String(corridas.length + 1),
        passageiro: novaCorreida.passageiro,
        motorista: novaCorreida.motorista,
        origem: novaCorreida.origem,
        destino: novaCorreida.destino,
        valor: parseFloat(novaCorreida.valor),
        pagamento: novaCorreida.pagamento,
        status: 'Em Progresso',
      };
      setCorridas([...corridas, corrida]);
      setNovaCorreida({ passageiro: '', motorista: '', origem: '', destino: '', valor: '', pagamento: 'DigitalCoin' });
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="bg-gradient-to-br from-indigo-600 to-blue-600 p-2 rounded-lg">
              <Car className="w-6 h-6 text-white" />
            </div>
            <h1 className="text-2xl font-bold text-gray-900">{APP_TITLE}</h1>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-600">Bem-vindo, <span className="font-semibold text-gray-900">Admin</span></span>
            <Button variant="secondary" size="sm">
              <LogOut className="w-4 h-4 mr-2" />
              Sair
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
                <Car className="w-4 h-4 text-indigo-600" />
                Total de Corridas
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-gray-900">{totalCorreidas}</div>
              <p className="text-xs text-gray-500 mt-1">Neste período</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
                <Users className="w-4 h-4 text-green-600" />
                Motoristas Ativos
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-gray-900">{totalMotoristas}</div>
              <p className="text-xs text-gray-500 mt-1">Na plataforma</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
                <DollarSign className="w-4 h-4 text-emerald-600" />
                Receita Total
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-gray-900">R$ {somaValores.toFixed(2)}</div>
              <p className="text-xs text-gray-500 mt-1">Todas as corridas</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-medium text-gray-600 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-blue-600" />
                Saldo Total
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-gray-900">R$ {saldoTotal.toFixed(2)}</div>
              <p className="text-xs text-gray-500 mt-1">Motoristas</p>
            </CardContent>
          </Card>
        </div>

        {/* Tabs */}
        <div className="space-y-6">
          <div className="flex gap-4 bg-white p-1 rounded-lg border border-gray-200">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`px-4 py-2 rounded-md font-medium transition-all ${
                activeTab === 'dashboard'
                  ? 'bg-indigo-50 text-indigo-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Dashboard
            </button>
            <button
              onClick={() => setActiveTab('corridas')}
              className={`px-4 py-2 rounded-md font-medium transition-all ${
                activeTab === 'corridas'
                  ? 'bg-indigo-50 text-indigo-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Corridas
            </button>
            <button
              onClick={() => setActiveTab('motoristas')}
              className={`px-4 py-2 rounded-md font-medium transition-all ${
                activeTab === 'motoristas'
                  ? 'bg-indigo-50 text-indigo-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Motoristas
            </button>
          </div>

          {/* Dashboard Tab */}
          {activeTab === 'dashboard' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Recent Rides */}
              <Card className="lg:col-span-2">
                <CardHeader>
                  <CardTitle>Corridas Recentes</CardTitle>
                  <CardDescription>Últimas transações do sistema</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {corridas.slice(0, 3).map((corrida) => (
                      <div key={corrida.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                        <div className="flex items-center gap-3 flex-1">
                          <div className="bg-indigo-100 p-2 rounded-lg">
                            <MapPin className="w-4 h-4 text-indigo-600" />
                          </div>
                          <div className="flex-1">
                            <p className="font-medium text-gray-900 text-sm">{corrida.passageiro}</p>
                            <p className="text-xs text-gray-500">{corrida.origem} → {corrida.destino}</p>
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="font-semibold text-gray-900">R$ {corrida.valor.toFixed(2)}</p>
                          <Badge variant={corrida.status === 'Concluída' ? 'default' : 'secondary'} className="text-xs mt-1">
                            {corrida.status}
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              {/* Top Drivers */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg">Top Motoristas</CardTitle>
                  <CardDescription>Melhor avaliados</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {motoristas.map((motorista) => (
                      <div key={motorista.nome} className="p-3 bg-gradient-to-r from-indigo-50 to-blue-50 rounded-lg">
                        <div className="flex justify-between items-start">
                          <div>
                            <p className="font-medium text-gray-900 text-sm">{motorista.nome}</p>
                            <div className="flex gap-2 mt-1">
                              <Badge variant="secondary" className="text-xs">⭐ {motorista.nota}</Badge>
                              <Badge variant="secondary" className="text-xs">{motorista.corridas} corridas</Badge>
                            </div>
                          </div>
                        </div>
                        <p className="text-sm font-semibold text-indigo-600 mt-2">R$ {motorista.saldo.toFixed(2)}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {/* Corridas Tab */}
          {activeTab === 'corridas' && (
            <div className="space-y-6">
              <Card>
                <CardHeader>
                  <CardTitle>Nova Corrida</CardTitle>
                  <CardDescription>Registre uma nova corrida no sistema</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Passageiro</label>
                      <input
                        type="text"
                        placeholder="Nome do passageiro"
                        value={novaCorreida.passageiro}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, passageiro: e.target.value })}
                        className="input-field"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Motorista</label>
                      <select
                        value={novaCorreida.motorista}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, motorista: e.target.value })}
                        className="input-field"
                      >
                        <option value="">Selecione um motorista</option>
                        {motoristas.map((m) => (
                          <option key={m.nome} value={m.nome}>{m.nome}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Origem</label>
                      <input
                        type="text"
                        placeholder="Local de origem"
                        value={novaCorreida.origem}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, origem: e.target.value })}
                        className="input-field"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Destino</label>
                      <input
                        type="text"
                        placeholder="Local de destino"
                        value={novaCorreida.destino}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, destino: e.target.value })}
                        className="input-field"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Valor (R$)</label>
                      <input
                        type="number"
                        placeholder="0.00"
                        value={novaCorreida.valor}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, valor: e.target.value })}
                        className="input-field"
                      />
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-700 block mb-2">Forma de Pagamento</label>
                      <select
                        value={novaCorreida.pagamento}
                        onChange={(e) => setNovaCorreida({ ...novaCorreida, pagamento: e.target.value })}
                        className="input-field"
                      >
                        <option value="DigitalCoin">DigitalCoin</option>
                        <option value="Cartão">Cartão</option>
                        <option value="Dinheiro">Dinheiro</option>
                      </select>
                    </div>
                  </div>
                  <Button onClick={handleCriarCorreida} className="w-full">
                    Criar Corrida
                  </Button>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Todas as Corridas</CardTitle>
                  <CardDescription>Lista completa de corridas cadastradas</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="bg-gray-50 border-b border-gray-200">
                        <tr>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Passageiro</th>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Motorista</th>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Rota</th>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Valor</th>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Pagamento</th>
                          <th className="px-4 py-3 text-left font-medium text-gray-700">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-200">
                        {corridas.map((corrida) => (
                          <tr key={corrida.id} className="hover:bg-gray-50">
                            <td className="px-4 py-3 text-gray-900 font-medium">{corrida.passageiro}</td>
                            <td className="px-4 py-3 text-gray-600">{corrida.motorista}</td>
                            <td className="px-4 py-3 text-gray-600 text-xs">{corrida.origem} → {corrida.destino}</td>
                            <td className="px-4 py-3 text-gray-900 font-semibold">R$ {corrida.valor.toFixed(2)}</td>
                            <td className="px-4 py-3"><Badge variant="secondary" className="text-xs">{corrida.pagamento}</Badge></td>
                            <td className="px-4 py-3"><Badge variant={corrida.status === 'Concluída' ? 'default' : 'warning'}>{corrida.status}</Badge></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}

          {/* Motoristas Tab */}
          {activeTab === 'motoristas' && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {motoristas.map((motorista) => (
                <Card key={motorista.nome}>
                  <CardHeader className="pb-4">
                    <div className="flex items-start justify-between">
                      <div>
                        <CardTitle className="text-lg">{motorista.nome}</CardTitle>
                        <CardDescription className="flex gap-2 mt-2">
                          <Badge variant="secondary">⭐ {motorista.nota}</Badge>
                          <Badge variant="secondary">{motorista.corridas} corridas</Badge>
                        </CardDescription>
                      </div>
                      <div className="bg-gradient-to-br from-indigo-100 to-blue-100 p-3 rounded-lg">
                        <Users className="w-5 h-5 text-indigo-600" />
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="p-3 bg-gradient-to-r from-emerald-50 to-green-50 rounded-lg">
                        <p className="text-xs text-gray-600 mb-1">Saldo Disponível</p>
                        <p className="text-2xl font-bold text-emerald-600">R$ {motorista.saldo.toFixed(2)}</p>
                      </div>
                      <Button className="w-full" size="sm">
                        Ver Detalhes
                      </Button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}