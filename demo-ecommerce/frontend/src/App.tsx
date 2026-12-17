import React, { useEffect, useState } from 'react';
import { Link, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { ShoppingBag, Search, User as UserIcon, ShieldAlert, LogOut, Package } from 'lucide-react';
import { api, CartItem, Order, Product, User } from './api/client';

function Navbar({ user, onLogout }: { user: User | null; onLogout: () => void }) {
  const [q, setQ] = useState('');
  const navigate = useNavigate();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (q.trim()) navigate(`/search?q=${encodeURIComponent(q.trim())}`);
  };

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between gap-4">
        <Link to="/" className="flex items-center gap-2 font-bold text-xl text-indigo-600">
          <ShoppingBag className="w-6 h-6" />
          <span>NovaMart</span>
          <span className="text-xs font-medium bg-amber-100 text-amber-800 px-2 py-0.5 rounded">Lab Demo</span>
        </Link>

        <form onSubmit={handleSearch} className="flex-1 max-w-md hidden sm:flex">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search products..."
            className="w-full border border-slate-300 rounded-l-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
          <button type="submit" className="bg-indigo-600 text-white px-3 rounded-r-lg hover:bg-indigo-700">
            <Search className="w-4 h-4" />
          </button>
        </form>

        <nav className="flex items-center gap-4 text-sm font-medium text-slate-700">
          <Link to="/products" className="hover:text-indigo-600">Products</Link>
          <Link to="/cart" className="hover:text-indigo-600">Cart</Link>
          {user ? (
            <>
              <Link to="/orders" className="hover:text-indigo-600">Orders</Link>
              <Link to="/profile" className="hover:text-indigo-600 flex items-center gap-1">
                <UserIcon className="w-4 h-4" /> {user.full_name.split(' ')[0]}
              </Link>
              <Link to="/admin" className="text-rose-600 hover:text-rose-700 flex items-center gap-1">
                <ShieldAlert className="w-4 h-4" /> Admin
              </Link>
              <button onClick={onLogout} className="text-slate-500 hover:text-slate-800" title="Logout">
                <LogOut className="w-4 h-4" />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="hover:text-indigo-600">Login</Link>
              <Link to="/register" className="bg-indigo-600 text-white px-3 py-1.5 rounded-lg hover:bg-indigo-700">
                Register
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}

function HomePage() {
  const [products, setProducts] = useState<Product[]>([]);
  useEffect(() => {
    api.get<Product[]>('/products').then((r) => setProducts(r.data.slice(0, 3))).catch(() => {});
  }, []);

  return (
    <div className="space-y-10">
      <section className="bg-gradient-to-r from-indigo-600 to-violet-600 text-white rounded-2xl p-8 md:p-12">
        <h1 className="text-3xl md:text-4xl font-bold mb-3">NovaMart Local E-Commerce Lab</h1>
        <p className="text-indigo-100 max-w-2xl mb-6">
          A full-stack synthetic storefront built for SecureGate AI vulnerability detection, automated code repair, and security verification.
        </p>
        <div className="flex gap-3">
          <Link to="/products" className="bg-white text-indigo-600 font-semibold px-5 py-2.5 rounded-lg hover:bg-indigo-50">
            Browse Catalog
          </Link>
          <Link to="/search" className="border border-white/40 text-white px-5 py-2.5 rounded-lg hover:bg-white/10">
            Search Products
          </Link>
        </div>
      </section>

      <section>
        <h2 className="text-xl font-bold mb-4">Featured Products</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {products.map((p) => (
            <Link key={p.id} to={`/products/${p.id}`} className="bg-white rounded-xl border border-slate-200 overflow-hidden hover:shadow-md transition">
              <img src={p.image_url} alt={p.name} referrerPolicy="no-referrer" className="w-full h-48 object-cover bg-slate-100" />
              <div className="p-4">
                <span className="text-xs font-semibold text-indigo-600 uppercase">{p.category}</span>
                <h3 className="font-semibold text-slate-900 mt-1">{p.name}</h3>
                <p className="text-slate-600 font-bold mt-2">${p.price.toFixed(2)}</p>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}

function ProductsPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [category, setCategory] = useState('');

  useEffect(() => {
    const params = category ? { category } : {};
    api.get<Product[]>('/products', { params }).then((r) => setProducts(r.data)).catch(() => setProducts([]));
  }, [category]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-2xl font-bold">Product Catalog</h1>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
        >
          <option value="">All Categories</option>
          <option value="Electronics">Electronics</option>
          <option value="Accessories">Accessories</option>
          <option value="Footwear">Footwear</option>
          <option value="Bags">Bags</option>
        </select>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
        {products.map((p) => (
          <Link key={p.id} to={`/products/${p.id}`} className="bg-white rounded-xl border border-slate-200 overflow-hidden hover:shadow-md transition">
            <img src={p.image_url} alt={p.name} className="w-full h-48 object-cover" />
            <div className="p-4">
              <span className="text-xs font-semibold text-indigo-600">{p.category}</span>
              <h3 className="font-semibold mt-1">{p.name}</h3>
              <p className="text-sm text-slate-500 line-clamp-2 mt-1">{p.description}</p>
              <p className="font-bold text-slate-900 mt-3">${p.price.toFixed(2)}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

function ProductDetailPage() {
  const { id } = useParams();
  const [product, setProduct] = useState<Product | null>(null);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    api.get<Product>(`/products/${id}`).then((r) => setProduct(r.data)).catch(() => {});
  }, [id]);

  const addToCart = async () => {
    try {
      await api.post('/cart/items', { product_id: Number(id), quantity: 1 });
      setMsg('Added to cart!');
    } catch {
      setMsg('Please log in first to add items to cart.');
    }
  };

  if (!product) return <p className="text-slate-500">Loading product...</p>;

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 md:p-8 grid md:grid-cols-2 gap-8">
      <img src={product.image_url} alt={product.name} referrerPolicy="no-referrer" className="w-full h-80 object-cover rounded-xl bg-slate-100" />
      <div className="space-y-4">
        <span className="text-xs font-semibold text-indigo-600 uppercase">{product.category}</span>
        <h1 className="text-2xl font-bold">{product.name}</h1>
        <p className="text-2xl font-bold text-slate-900">${product.price.toFixed(2)}</p>
        <p className="text-slate-600">{product.description}</p>
        <p className="text-sm text-slate-500">In Stock: {product.stock} units</p>
        <button onClick={addToCart} className="bg-indigo-600 text-white px-6 py-2.5 rounded-lg font-medium hover:bg-indigo-700">
          Add to Cart
        </button>
        {msg && <p className="text-sm text-indigo-600 font-medium">{msg}</p>}
      </div>
    </div>
  );
}

function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [query, setQuery] = useState(searchParams.get('q') || '');
  const [results, setResults] = useState<Product[]>([]);

  useEffect(() => {
    const q = searchParams.get('q');
    if (q) {
      api.get<Product[]>('/products/search', { params: { q } }).then((r) => setResults(r.data)).catch(() => setResults([]));
    }
  }, [searchParams]);

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) setSearchParams({ q: query.trim() });
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Search Products</h1>
      <form onSubmit={submit} className="flex gap-2 max-w-lg">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter product name or keyword..."
          className="flex-1 border border-slate-300 rounded-lg px-3 py-2"
        />
        <button type="submit" className="bg-indigo-600 text-white px-5 py-2 rounded-lg">Search</button>
      </form>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        {results.map((p) => (
          <Link key={p.id} to={`/products/${p.id}`} className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <img src={p.image_url} alt={p.name} referrerPolicy="no-referrer" className="w-full h-40 object-cover bg-slate-100" />
            <div className="p-4">
              <span className="text-xs font-semibold text-indigo-600 uppercase">{p.category}</span>
              <h3 className="font-semibold mt-1">{p.name}</h3>
              <p className="text-sm text-slate-500 line-clamp-2 mt-1">{p.description}</p>
              <p className="font-bold mt-2">${p.price.toFixed(2)}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}

function AuthPage({ mode, onAuth }: { mode: 'login' | 'register'; onAuth: (u: User) => void }) {
  const [email, setEmail] = useState(mode === 'login' ? 'customer@example.com' : '');
  const [password, setPassword] = useState(mode === 'login' ? 'CustomerPass123!' : '');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const url = mode === 'login' ? '/auth/login' : '/auth/register';
      const body = mode === 'login' ? { email, password } : { email, password, full_name: fullName };
      const res = await api.post(url, body);
      localStorage.setItem('novamart_token', res.data.access_token);
      onAuth(res.data.user);
      navigate('/');
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Authentication failed');
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white rounded-2xl border border-slate-200 p-6 space-y-4">
      <h1 className="text-2xl font-bold">{mode === 'login' ? 'Sign In' : 'Create Account'}</h1>
      {error && <div className="bg-rose-50 text-rose-700 text-sm p-3 rounded-lg">{error}</div>}
      <form onSubmit={submit} className="space-y-4">
        {mode === 'register' && (
          <input value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Full Name" required className="w-full border rounded-lg px-3 py-2" />
        )}
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Email" required className="w-full border rounded-lg px-3 py-2" />
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" required className="w-full border rounded-lg px-3 py-2" />
        <button type="submit" className="w-full bg-indigo-600 text-white py-2.5 rounded-lg font-medium hover:bg-indigo-700">
          {mode === 'login' ? 'Login' : 'Register'}
        </button>
      </form>
    </div>
  );
}

function CartPage() {
  const [items, setItems] = useState<CartItem[]>([]);
  const load = () => api.get<CartItem[]>('/cart').then((r) => setItems(r.data)).catch(() => {});
  useEffect(() => { load(); }, []);

  const remove = async (id: number) => {
    await api.delete(`/cart/items/${id}`);
    load();
  };

  const total = items.reduce((sum, i) => sum + i.product.price * i.quantity, 0);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Shopping Cart</h1>
      {items.length === 0 ? (
        <p className="text-slate-500">Your cart is empty.</p>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 divide-y">
          {items.map((i) => (
            <div key={i.id} className="p-4 flex items-center justify-between">
              <div>
                <h3 className="font-semibold">{i.product.name}</h3>
                <p className="text-sm text-slate-500">Qty: {i.quantity} × ${i.product.price.toFixed(2)}</p>
              </div>
              <button onClick={() => remove(i.id)} className="text-rose-600 text-sm hover:underline">Remove</button>
            </div>
          ))}
          <div className="p-4 flex items-center justify-between bg-slate-50">
            <span className="font-bold text-lg">Total: ${total.toFixed(2)}</span>
            <Link to="/checkout" className="bg-indigo-600 text-white px-5 py-2 rounded-lg font-medium">Proceed to Checkout</Link>
          </div>
        </div>
      )}
    </div>
  );
}

function CheckoutPage() {
  const [address, setAddress] = useState('123 Cyber Way, Austin, TX');
  const [status, setStatus] = useState('');
  const navigate = useNavigate();

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/orders/checkout', { shipping_address: address, payment_method: 'simulated_card' });
      navigate('/orders');
    } catch (err: any) {
      setStatus(err?.response?.data?.detail || 'Checkout failed');
    }
  };

  return (
    <div className="max-w-lg mx-auto bg-white rounded-2xl border border-slate-200 p-6 space-y-4">
      <h1 className="text-2xl font-bold">Simulated Checkout</h1>
      <p className="text-xs bg-amber-50 text-amber-800 p-2 rounded">Simulated payment only — never enter real payment details.</p>
      {status && <p className="text-rose-600 text-sm">{status}</p>}
      <form onSubmit={submit} className="space-y-4">
        <input value={address} onChange={(e) => setAddress(e.target.value)} placeholder="Shipping Address" required className="w-full border rounded-lg px-3 py-2" />
        <button type="submit" className="w-full bg-indigo-600 text-white py-2.5 rounded-lg font-medium">Place Simulated Order</button>
      </form>
    </div>
  );
}

function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  useEffect(() => {
    api.get<Order[]>('/orders').then((r) => setOrders(r.data)).catch(() => {});
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Order History</h1>
      {orders.map((o) => (
        <div key={o.id} className="bg-white rounded-xl border border-slate-200 p-4 flex justify-between items-center">
          <div>
            <p className="font-semibold flex items-center gap-2"><Package className="w-4 h-4 text-indigo-600" /> Order #{o.id}</p>
            <p className="text-sm text-slate-500">{o.shipping_address}</p>
            {o.payment && <p className="text-xs text-emerald-700 mt-1">Ref: {o.payment.transaction_ref}</p>}
          </div>
          <div className="text-right">
            <p className="font-bold">${o.total_amount.toFixed(2)}</p>
            <span className="text-xs bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded">{o.status}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

function ProfilePage({ user, onUpdate }: { user: User | null; onUpdate: (u: User) => void }) {
  const [name, setName] = useState(user?.full_name || '');
  const [saved, setSaved] = useState(false);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.put<User>('/auth/profile', { full_name: name });
    onUpdate(res.data);
    setSaved(true);
  };

  if (!user) return <p>Please log in.</p>;
  return (
    <div className="max-w-md bg-white rounded-2xl border border-slate-200 p-6 space-y-4">
      <h1 className="text-2xl font-bold">User Profile</h1>
      <p className="text-sm text-slate-500">Email: {user.email} • Role: {user.role}</p>
      <form onSubmit={save} className="space-y-3">
        <input value={name} onChange={(e) => setName(e.target.value)} className="w-full border rounded-lg px-3 py-2" />
        <button type="submit" className="bg-indigo-600 text-white px-4 py-2 rounded-lg">Save Profile</button>
        {saved && <p className="text-emerald-600 text-sm">Profile updated!</p>}
      </form>
    </div>
  );
}

function AdminPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get<User[]>('/admin/users').then((r) => setUsers(r.data)).catch((e) => setError(e?.response?.data?.detail || 'Access denied'));
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">Admin Dashboard</h1>
      {error ? (
        <div className="bg-rose-50 text-rose-700 p-4 rounded-xl">{error}</div>
      ) : (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-50 border-b">
              <tr><th className="p-3">ID</th><th className="p-3">Name</th><th className="p-3">Email</th><th className="p-3">Role</th></tr>
            </thead>
            <tbody className="divide-y">
              {users.map((u) => (
                <tr key={u.id}><td className="p-3">{u.id}</td><td className="p-3">{u.full_name}</td><td className="p-3">{u.email}</td><td className="p-3">{u.role}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    if (localStorage.getItem('novamart_token')) {
      api.get<User>('/auth/profile').then((r) => setUser(r.data)).catch(() => localStorage.removeItem('novamart_token'));
    }
  }, []);

  const logout = () => {
    localStorage.removeItem('novamart_token');
    setUser(null);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar user={user} onLogout={logout} />
      <main className="max-w-6xl w-full mx-auto px-4 py-8 flex-1">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/products" element={<ProductsPage />} />
          <Route path="/products/:id" element={<ProductDetailPage />} />
          <Route path="/search" element={<SearchPage />} />
          <Route path="/login" element={<AuthPage mode="login" onAuth={setUser} />} />
          <Route path="/register" element={<AuthPage mode="register" onAuth={setUser} />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/orders" element={<OrdersPage />} />
          <Route path="/profile" element={<ProfilePage user={user} onUpdate={setUser} />} />
          <Route path="/admin" element={<AdminPage />} />
        </Routes>
      </main>
    </div>
  );
}
